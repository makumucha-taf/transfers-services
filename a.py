
import sqlite3

# Connect to the database
connection = sqlite3.connect("wiremit.db")

# Enable foreign keys
connection.execute("PRAGMA foreign_keys = ON")

# Create a cursor
cursor = connection.cursor()

# Execute the database schema
with open("database/schema.sql", "r") as file:
    schema = file.read()

cursor.executescript(schema)

# Insert sample data
with open("database/seed.sql", "r") as file:
    seed = file.read()

cursor.executescript(seed)

# Save changes
connection.commit()

print("Database created successfully!")
print("Sample data inserted successfully!")

# Display customers
cursor.execute("SELECT * FROM customers")

customers = cursor.fetchall()

print("\nCUSTOMERS:")

for customer in customers:
    print(customer)

# Close connection
connection.close()
