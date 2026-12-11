
from flask import Flask, jsonify, request
import sqlite3

from decimal import Decimal, InvalidOperation
from fee_calculator import calculate_fee


# =========================================
# FLASK APPLICATION CONFIGURATION
# =========================================

app = Flask(__name__)

DATABASE = "wiremit.db"


# =========================================
# DATABASE CONNECTION
# =========================================

def get_db_connection():

    connection = sqlite3.connect(
        f"file:{DATABASE}?mode=rw",
        uri=True
    )

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# =========================================
# ENDPOINT 1: HEALTH CHECK
# GET /health
# =========================================

@app.route("/health", methods=["GET"])
def health():

    connection = None

    try:

        connection = get_db_connection()

        connection.execute("SELECT 1")

        return jsonify({
            "status": "ok"
        }), 200

    except sqlite3.Error:

        return jsonify({
            "status": "error",
            "message": "Database connection failed"
        }), 500

    finally:

        if connection is not None:
            connection.close()


# =========================================
# ENDPOINT 2: CREATE A TRANSFER
# POST /transfers
# =========================================

@app.route("/transfers", methods=["POST"])
def create_transfer():

    data = request.get_json(silent=True)

    # Check whether valid JSON was provided
    if not isinstance(data, dict):

        return jsonify({
            "error": "A valid JSON request body is required"
        }), 400

    # Check required fields
    required_fields = ["customerId", "recipientId", "amount"]

    if not all(field in data for field in required_fields):

        return jsonify({
            "error": "customerId, recipientId and amount are required"
        }), 400

    # Validate customer ID
    customer_id = data["customerId"]

    if (isinstance(customer_id, bool) or
            not isinstance(customer_id, int) or customer_id <= 0):

        return jsonify({
            "error": "Invalid customerId"
        }), 400

    # Validate recipient ID
    recipient_id = data["recipientId"]

    if (isinstance(recipient_id, bool) or
            not isinstance(recipient_id, int) or recipient_id <= 0):

        return jsonify({
            "error": "Invalid recipientId"
        }), 400

    # Validate amount
    try:

        amount = Decimal(str(data["amount"]))

        if not amount.is_finite():
            raise InvalidOperation

        # Amount must have no more than two decimal places
        if amount != amount.quantize(Decimal("0.01")):

            return jsonify({
                "error": "Amount cannot have more than two decimal places"
            }), 400

    except (InvalidOperation, ValueError, TypeError):

        return jsonify({
            "error": "Amount must be a valid number"
        }), 400

    # Check minimum and maximum amount
    if amount < Decimal("10.00") or amount > Decimal("1000.00"):

        return jsonify({
            "error": "Transfer amount must be between USD 10 and USD 1,000"
        }), 400

    # Convert amount into cents
    amount_cents = int(amount * 100)

    # Calculate transfer fee using Task 2 function
    fee = calculate_fee(amount)

    fee_cents = int(fee * 100)

    # Calculate total amount
    total_cents = amount_cents + fee_cents

    connection = None

    try:

        connection = get_db_connection()

        # Check whether customer exists
        customer = connection.execute(
            """
            SELECT id
            FROM customers
            WHERE id = ?
            """,
            (customer_id,)
        ).fetchone()

        if customer is None:

            return jsonify({
                "error": "Customer does not exist"
            }), 400

        # Check whether recipient belongs to customer
        recipient = connection.execute(
            """
            SELECT id
            FROM recipients
            WHERE id = ? AND customer_id = ?
            """,
            (recipient_id, customer_id)
        ).fetchone()

        if recipient is None:

            return jsonify({
                "error": "Recipient does not belong to this customer or does not exist"
            }), 400

        # Insert transfer into database
        cursor = connection.execute(
            """
            INSERT INTO transfers
            (
                customer_id,
                recipient_id,
                amount_cents,
                fee_cents,
                total_cents,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                recipient_id,
                amount_cents,
                fee_cents,
                total_cents,
                "PENDING"
            )
        )

        # Get newly created transfer ID
        transfer_id = cursor.lastrowid

        # Save changes
        connection.commit()

        # Return created transfer
        return jsonify({

            "id": transfer_id,
            "customerId": customer_id,
            "recipientId": recipient_id,
            "amount": f"{amount:.2f}",
            "fee": f"{fee:.2f}",
            "total": f"{Decimal(total_cents) / 100:.2f}",
            "status": "PENDING"

        }), 201

    except sqlite3.Error:

        if connection is not None:
            connection.rollback()

        return jsonify({
            "error": "Unable to create transfer"
        }), 500

    finally:

        if connection is not None:
            connection.close()


# =========================================
# ENDPOINT 3: GET A TRANSFER BY ID
# GET /transfers/<id>
# =========================================

@app.route("/transfers/<int:transfer_id>", methods=["GET"])
def get_transfer(transfer_id):

    connection = None

    try:

        connection = get_db_connection()

        # Retrieve transfer with customer and recipient details
        transfer = connection.execute(
            """
            SELECT
                t.id,
                t.customer_id,
                t.recipient_id,
                t.amount_cents,
                t.fee_cents,
                t.total_cents,
                t.status,
                t.created_at,
                c.full_name AS customer_name,
                r.full_name AS recipient_name

            FROM transfers t

            JOIN customers c
                ON t.customer_id = c.id

            JOIN recipients r
                ON t.recipient_id = r.id

            WHERE t.id = ?
            """,
            (transfer_id,)
        ).fetchone()

        # Check whether transfer exists
        if transfer is None:

            return jsonify({
                "error": "Transfer not found"
            }), 404

        # Return transfer details
        return jsonify({

            "id": transfer["id"],
            "customerId": transfer["customer_id"],
            "customerName": transfer["customer_name"],
            "recipientId": transfer["recipient_id"],
            "recipientName": transfer["recipient_name"],
            "amount": f"{transfer['amount_cents'] / 100:.2f}",
            "fee": f"{transfer['fee_cents'] / 100:.2f}",
            "total": f"{transfer['total_cents'] / 100:.2f}",
            "status": transfer["status"],
            "createdAt": transfer["created_at"]

        }), 200

    except sqlite3.Error:

        return jsonify({
            "error": "Unable to retrieve transfer"
        }), 500

    finally:

        if connection is not None:
            connection.close()


# =========================================
# ENDPOINT 4: CANCEL A TRANSFER
# PATCH /transfers/<id>/cancel
# =========================================

@app.route("/transfers/<int:transfer_id>/cancel", methods=["PATCH"])
def cancel_transfer(transfer_id):

    connection = None

    try:

        connection = get_db_connection()

        # Find the transfer
        transfer = connection.execute(
            """
            SELECT id, status
            FROM transfers
            WHERE id = ?
            """,
            (transfer_id,)
        ).fetchone()

        # Check whether transfer exists
        if transfer is None:

            return jsonify({
                "error": "Transfer not found"
            }), 404

        # Only pending transfers can be cancelled
        if transfer["status"] != "PENDING":

            return jsonify({
                "error": "Only pending transfers can be cancelled"
            }), 409

        # Update transfer status
        connection.execute(
            """
            UPDATE transfers
            SET status = 'CANCELLED'
            WHERE id = ?
            """,
            (transfer_id,)
        )

        # Save changes
        connection.commit()

        return jsonify({
            "message": "Transfer cancelled successfully",
            "transferId": transfer_id,
            "status": "CANCELLED"
        }), 200

    except sqlite3.Error:

        if connection is not None:
            connection.rollback()

        return jsonify({
            "error": "Unable to cancel transfer"
        }), 500

    finally:

        if connection is not None:
            connection.close()


# =========================================
# ENDPOINT 5: GET CUSTOMER TRANSFERS
# GET /customers/<id>/transfers
# =========================================

@app.route("/customers/<int:customer_id>/transfers", methods=["GET"])
def get_customer_transfers(customer_id):

    connection = None

    try:

        connection = get_db_connection()

        # Check whether customer exists
        customer = connection.execute(
            """
            SELECT id
            FROM customers
            WHERE id = ?
            """,
            (customer_id,)
        ).fetchone()

        if customer is None:

            return jsonify({
                "error": "Customer not found"
            }), 404

        # Get optional status filter
        status = request.args.get("status")

        # Check whether the supplied status is valid
        allowed_statuses = [
            "PENDING",
            "PAID",
            "FAILED",
            "CANCELLED"
        ]

        if status is not None:

            status = status.upper()

            if status not in allowed_statuses:

                return jsonify({
                    "error": "Invalid status. Use PENDING, PAID, FAILED or CANCELLED"
                }), 400

        # Retrieve transfers
        if status:

            transfers = connection.execute(
                """
                SELECT
                    id,
                    customer_id,
                    recipient_id,
                    amount_cents,
                    fee_cents,
                    total_cents,
                    status,
                    created_at
                FROM transfers
                WHERE customer_id = ? AND status = ?
                ORDER BY created_at DESC, id DESC
                """,
                (customer_id, status)
            ).fetchall()

        else:

            transfers = connection.execute(
                """
                SELECT
                    id,
                    customer_id,
                    recipient_id,
                    amount_cents,
                    fee_cents,
                    total_cents,
                    status,
                    created_at
                FROM transfers
                WHERE customer_id = ?
                ORDER BY created_at DESC, id DESC
                """,
                (customer_id,)
            ).fetchall()

        # Convert database records into JSON
        result = []

        for transfer in transfers:

            result.append({

                "id": transfer["id"],
                "customerId": transfer["customer_id"],
                "recipientId": transfer["recipient_id"],
                "amount": f"{transfer['amount_cents'] / 100:.2f}",
                "fee": f"{transfer['fee_cents'] / 100:.2f}",
                "total": f"{transfer['total_cents'] / 100:.2f}",
                "status": transfer["status"],
                "createdAt": transfer["created_at"]

            })

        return jsonify({

            "customerId": customer_id,
            "count": len(result),
            "transfers": result

        }), 200

    except sqlite3.Error:

        return jsonify({
            "error": "Unable to retrieve customer transfers"
        }), 500

    finally:

        if connection is not None:
            connection.close()


# =========================================
# START FLASK APPLICATION
# =========================================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)