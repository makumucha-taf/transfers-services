
import sqlite3
import pytest

import app as app_module


# =========================================
# TEST DATABASE SETUP
# =========================================

@pytest.fixture
def client(tmp_path, monkeypatch):

    # Create a temporary database for testing
    database_path = tmp_path / "test_wiremit.db"

    # Tell Flask to use the temporary database
    monkeypatch.setattr(
        app_module,
        "DATABASE",
        str(database_path)
    )

    # Read the database schema
    with open("database/schema.sql", "r") as file:
        schema = file.read()

    # Create the database tables
    connection = sqlite3.connect(database_path)

    connection.executescript(schema)

    # Add a test customer
    connection.execute(
        """
        INSERT INTO customers (full_name, email)
        VALUES (?, ?)
        """,
        ("Test Customer", "test@example.com")
    )

    # Add a recipient belonging to the customer
    connection.execute(
        """
        INSERT INTO recipients (customer_id, full_name, phone)
        VALUES (?, ?, ?)
        """,
        (1, "Test Recipient", "0771234567")
    )

    connection.commit()
    connection.close()

    # Create Flask test client
    app_module.app.config["TESTING"] = True

    with app_module.app.test_client() as test_client:
        yield test_client


# =========================================
# TEST 1: HEALTH CHECK
# =========================================

def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json["status"] == "ok"


# =========================================
# TEST 2: CREATE A VALID TRANSFER
# =========================================

def test_create_transfer(client):

    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 100
        }
    )

    assert response.status_code == 201

    assert response.json["amount"] == "100.00"

    assert response.json["fee"] == "3.00"

    assert response.json["total"] == "103.00"

    assert response.json["status"] == "PENDING"


# =========================================
# TEST 3: REJECT AN INVALID AMOUNT
# =========================================

def test_create_transfer_invalid_amount(client):

    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 5
        }
    )

    assert response.status_code == 400

    assert "error" in response.json


# =========================================
# TEST 4: GET AN EXISTING TRANSFER
# =========================================

def test_get_transfer(client):

    # First create a transfer
    create_response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 100
        }
    )

    transfer_id = create_response.json["id"]

    # Retrieve the transfer
    response = client.get(
        f"/transfers/{transfer_id}"
    )

    assert response.status_code == 200

    assert response.json["id"] == transfer_id

    assert response.json["status"] == "PENDING"


# =========================================
# TEST 5: REJECT A NON-EXISTING TRANSFER
# =========================================

def test_get_non_existing_transfer(client):

    response = client.get("/transfers/9999")

    assert response.status_code == 404

    assert response.json["error"] == "Transfer not found"