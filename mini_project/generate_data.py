
import os
import random
from datetime import datetime, timedelta

import pandas as pd
import numpy as np


# Reproducibility
random.seed(42)
np.random.seed(42)

# Configuration
NUM_ROWS = 250
OUTPUT_DIR = "data"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "purchase_orders.csv")

# Synthetic supplier names
suppliers = [
    "ABC Manufacturing",
    "Global Industrial Supplies",
    "Prime Components Ltd",
    "Techno Parts India",
    "Reliable Materials Co",
    "Sunrise Distributors",
    "Metro Engineering Supplies",
    "Apex Industrial Solutions",
    "Dynamic Components",
    "Universal Traders",
    "Precision Parts Ltd",
    "Eastern Manufacturing",
]

# Product price ranges for realistic variation
price_ranges = [
    (50, 150),
    (100, 300),
    (200, 500),
    (500, 1000),
    (1000, 2500),
    (2500, 5000),
]

# Date configuration
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2026, 12, 7)
TODAY = datetime.now().date()

purchase_orders = []

for i in range(1, NUM_ROWS + 1):

    # Unique purchase order ID
    po_id = f"PO-{i:05d}"

    # Select supplier
    supplier = random.choice(suppliers)

    # Generate order date
    order_date = START_DATE + timedelta(
        days=random.randint(0, (END_DATE - START_DATE).days)
    )

    # Expected delivery duration (5-30 days)
    delivery_days = random.randint(5, 30)

    expected_date = order_date + timedelta(days=delivery_days)

    # Generate realistic delivery scenarios
    delivery_status = random.choices(
        ["early", "on_time", "delayed", "pending"],
        weights=[15, 40, 30, 15],
        k=1
    )[0]

    if delivery_status == "pending":
        received_date = pd.NaT

    elif delivery_status == "early":
        received_date = expected_date - timedelta(
            days=random.randint(1, 5)
        )

    elif delivery_status == "on_time":
        received_date = expected_date + timedelta(
            days=random.randint(-1, 1)
        )

    else:
        received_date = expected_date + timedelta(
            days=random.randint(2, 20)
        )

    # Avoid future received dates
    if pd.notna(received_date) and received_date.date() > TODAY:
        received_date = pd.NaT

    # Units ordered
    units_ordered = random.randint(50, 2000)

    # Generate rejection quantities
    rejection_rate = random.choices(
        [0, 0.01, 0.02, 0.05, 0.10, 0.15],
        weights=[20, 20, 25, 20, 10, 5],
        k=1
    )[0]

    units_rejected = int(units_ordered * rejection_rate)

    # Ensure rejected units never exceed ordered units
    units_rejected = min(units_rejected, units_ordered)

    # Generate realistic unit price
    price_range = random.choice(price_ranges)

    unit_price = round(
        random.uniform(price_range[0], price_range[1]), 2
    )

    purchase_orders.append({
        "po_id": po_id,
        "supplier": supplier,
        "order_date": order_date.date(),
        "expected_date": expected_date.date(),
        "received_date": (
            received_date.date()
            if pd.notna(received_date)
            else None
        ),
        "units_ordered": units_ordered,
        "units_rejected": units_rejected,
        "unit_price": unit_price,
    })


# Create DataFrame with exactly eight columns
columns = [
    "po_id",
    "supplier",
    "order_date",
    "expected_date",
    "received_date",
    "units_ordered",
    "units_rejected",
    "unit_price",
]

df = pd.DataFrame(purchase_orders, columns=columns)

# Validate dataset
assert len(df) >= 200
assert len(df.columns) == 8
assert df["po_id"].is_unique
assert df["supplier"].nunique() >= 10
assert (df["units_rejected"] <= df["units_ordered"]).all()
assert (pd.to_datetime(df["expected_date"]) >= pd.to_datetime(df["order_date"])).all()

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Save CSV
df.to_csv(OUTPUT_FILE, index=False)

print("Purchase order dataset generated successfully!")
print(f"File location: {OUTPUT_FILE}")
print(f"Total records: {len(df)}")
print(f"Total suppliers: {df['supplier'].nunique()}")
print(f"Pending orders: {df['received_date'].isna().sum()}")
print("\nDataset preview:")
print(df.head(10).to_string(index=False))
