"""
db_setup.py

Creates and populates sales database
with thousands of realistic dummy records.
"""

from sqlalchemy import create_engine, text
import random
from core.config import config
from core.constants import CommonConstants

engine = create_engine(config.database_url)

def generate_dummy_data(num_records=5000):
    """
    Generates dummy sales records.
    """

    data = []

    for _ in range(num_records):
        product = random.choice(CommonConstants.PRODUCTS)
        region = random.choice(CommonConstants.REGIONS)
        year = random.choice(CommonConstants.YEARS)

        # Realistic price logic
        base_price = {
            "Laptop": random.randint(8000, 20000),
            "Phone": random.randint(5000, 15000),
            "Tablet": random.randint(4000, 12000),
            "Monitor": random.randint(3000, 10000),
            "Keyboard": random.randint(500, 3000),
        }

        amount = base_price[product]

        data.append({
            "product": product,
            "region": region,
            "amount": amount,
            "year": year
        })

    return data


def initialize_database():

    with engine.connect() as conn:

        # Create table
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT NOT NULL,
            region TEXT NOT NULL,
            amount FLOAT NOT NULL,
            year INTEGER NOT NULL
        )
        """))

        # Clear previous data
        conn.execute(text("DELETE FROM sales"))

        # Generate dummy records
        dummy_data = generate_dummy_data(5000)

        # Bulk insert (efficient)
        conn.execute(
            text("""
            INSERT INTO sales (product, region, amount, year)
            VALUES (:product, :region, :amount, :year)
            """),
            dummy_data
        )

        conn.commit()

    print("Database initialized with 5000 dummy records!")


if __name__ == "__main__":
    initialize_database()