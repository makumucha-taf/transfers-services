# transfers-services
# Wiremit Money Transfer API

## 1. Project Overview

The Wiremit Money Transfer API is a RESTful application developed using Python, Flask and SQLite. It allows customers to create and manage money transfers to registered recipients.

The system calculates transfer fees, validates transactions, retrieves transfer information and allows pending transfers to be cancelled.

## 2. Technologies Used

- Python
- Flask
- SQLite
- Pytest
- Git and GitHub

## 3. Project Features

- Customer and recipient database management.
- Create money transfers.
- Automatically calculate transfer fees.
- Validate transfer amounts.
- Retrieve individual transfers.
- Cancel pending transfers.
- Retrieve customer transfers.
- Filter transfers by status.
- Automated testing.

## 4. Business Rules

- Minimum transfer amount: USD 10.
- Maximum transfer amount: USD 1,000.
- Transfer fee: 3% of the transfer amount.
- Minimum transfer fee: USD 2.
- Only pending transfers can be cancelled.

## 5. Project Structure

```text
wiremit-transfers/
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   └── queries.sql
├── tests/
│   ├── test_api.py
│   └── test_fee_calculator.py
├── app.py
├── fee_calculator.py
├── requirements.txt
└── README.md
```

## 6. Installation and Setup

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project:

```bash
cd wiremit-transfers
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Ensure the SQLite database has been created and populated using the SQL files.

## 7. Running the Application

Start the Flask server:

```bash
python app.py
```

The API will be available at:

```text
http://127.0.0.1:5000
```

## 8. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API status |
| POST | `/transfers` | Create a transfer |
| GET | `/transfers/{id}` | Retrieve a transfer |
| PATCH | `/transfers/{id}/cancel` | Cancel a pending transfer |
| GET | `/customers/{id}/transfers` | Retrieve customer transfers |

Filter transfers by status:

```text
GET /customers/1/transfers?status=PENDING
```

## 9. Testing

Run all automated tests:

```bash
python -m pytest -v
```

Run fee calculation tests separately:

```bash
python -m unittest discover -s tests -v
```

## 10. Docker

Docker setup was not completed because I was unable to download Docker Desktop due to internet data limitations. However, the initial Dockerfile and `.dockerignore` files were prepared. I intend to complete the containerisation process when sufficient internet data is available.

## 11. Database

The application uses SQLite for data storage.

The database contains three main tables:

- Customers
- Recipients
- Transfers

SQL queries are provided in `database/queries.sql`.

## 12. Author

**Project:** Wiremit Money Transfer API  
**Language:** Python  
**Database:** SQLite  
**Framework:** Flask

Developed as part of the Wiremit Graduate Trainee Engineering practical assessment.
