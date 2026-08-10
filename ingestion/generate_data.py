import csv
import random
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker
fake = Faker()
Faker.seed(42)
random.seed(42)

# Configuration
NUM_ORDERS = 300
NUM_PAYMENTS = 280
NUM_AD_SPEND = 150

def generate_datasets():
    # ---------------------------------------------------------
    # 1. GENERATE ORDERS
    # ---------------------------------------------------------
    orders = []
    order_ids = [1000 + i for i in range(NUM_ORDERS)]
    customer_ids = [fake.random_int(5000, 5500) for _ in range(100)] # 100 unique customers
    
    start_date = datetime(2026, 1, 1)
    
    for i in range(NUM_ORDERS):
        order_id = order_ids[i]
        customer_id = random.choice(customer_ids)
        
        # Simulating random dates over a 6-month period
        days_offset = random.randint(0, 180)
        order_datetime = start_date + timedelta(days=days_offset)
        
        # Introduce mixed date formats (Messiness #1)
        if random.random() < 0.05:
            order_date = order_datetime.strftime("%d/%m/%Y") # DD/MM/YYYY
        elif random.random() < 0.05:
            order_date = order_datetime.strftime("%b %d, %Y") # Mon DD, YYYY
        else:
            order_date = order_datetime.strftime("%Y-%m-%d") # Standard ISO
            
        # Realistic e-commerce amounts
        amount = round(random.uniform(15.0, 350.0), 2)
        
        # Introduce null amounts for canceled/draft orders (Messiness #2)
        status = random.choices(["completed", "pending", "returned", "cancelled"], weights=[0.75, 0.15, 0.07, 0.03])[0]
        if status == "cancelled" and random.random() < 0.5:
            amount = ""
            
        orders.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_date": order_date,
            "amount": amount,
            "status": status
        })
        
    # Introduce duplicate orders (Messiness #3)
    duplicate_count = 8
    for _ in range(duplicate_count):
        dup_base = random.choice(orders)
        orders.append(dup_base.copy())
        
    # Shuffle to mix duplicates throughout the dataset
    random.shuffle(orders)

    # ---------------------------------------------------------
    # 2. GENERATE PAYMENTS
    # ---------------------------------------------------------
    payments = []
    payment_methods = ["credit_card", "paypal", "apple_pay", "bank_transfer"]
    
    # Track order amounts to create matching payment records
    order_lookup = {o["order_id"]: o["amount"] for o in orders if o["amount"] != ""}
    valid_order_ids = list(order_lookup.keys())
    
    for i in range(NUM_PAYMENTS):
        payment_id = 2000 + i
        # Most payments reference a valid order, a few might be orphaned/typos (Messiness #4)
        if random.random() < 0.02:
            order_id = random.randint(9000, 9999) 
            paid_amount = round(random.uniform(10.0, 100.0), 2)
        else:
            order_id = random.choice(valid_order_ids)
            base_amount = order_lookup[order_id]
            
            # Most pay exactly, some underpay/overpay slightly
            pay_variant = random.choices(["exact", "partial", "overpay"], weights=[0.90, 0.07, 0.03])[0]
            if pay_variant == "exact":
                paid_amount = base_amount
            elif pay_variant == "partial":
                paid_amount = round(base_amount * random.uniform(0.5, 0.9), 2)
            else:
                paid_amount = round(base_amount + random.uniform(1.0, 15.0), 2)

        # Payment date is usually shortly after order date
        matching_orders = [o for o in orders if o["order_id"] == order_id]
        if matching_orders:
            try:
                base_dt = datetime.strptime(str(matching_orders[0]["order_date"]), "%Y-%m-%d")
            except ValueError:
                base_dt = start_date + timedelta(days=random.randint(0, 180))
        else:
            base_dt = start_date + timedelta(days=random.randint(0, 180))
            
        pay_datetime = base_dt + timedelta(days=random.randint(0, 3))
        payment_date = pay_datetime.strftime("%Y-%m-%d")
        method = random.choice(payment_methods)
        
        # Introduce missing payment methods (Messiness #5)
        if random.random() < 0.03:
            method = ""

        payments.append({
            "payment_id": payment_id,
            "order_id": order_id,
            "paid_amount": paid_amount,
            "payment_date": payment_date,
            "method": method
        })

    # ---------------------------------------------------------
    # 3. GENERATE AD SPEND
    # ---------------------------------------------------------
    ad_spend = []
    channels = ["google_ads", "facebook", "tiktok", "instagram", "linkedin"]
    
    for i in range(NUM_AD_SPEND):
        days_offset = random.randint(0, 180)
        ad_datetime = start_date + timedelta(days=days_offset)
        date_str = ad_datetime.strftime("%Y-%m-%d")
        channel = random.choice(channels)
        
        if channel in ["google_ads", "facebook"]:
            spend = round(random.uniform(50.0, 500.0), 2)
            impressions = random.randint(5000, 50000)
            clicks = int(impressions * random.uniform(0.02, 0.08))
        else:
            spend = round(random.uniform(30.0, 300.0), 2)
            impressions = random.randint(3000, 30000)
            clicks = int(impressions * random.uniform(0.01, 0.05))
            
        # Introduce a null spend record with active clicks (Messiness #6)
        if random.random() < 0.04:
            spend = ""

        ad_spend.append({
            "date": date_str,
            "channel": channel,
            "spend": spend,
            "clicks": clicks,
            "impressions": impressions
        })

    # Save to local CSV files
    write_csv("data/orders.csv", ["order_id", "customer_id", "order_date", "amount", "status"], orders)
    write_csv("data/payments.csv", ["payment_id", "order_id", "paid_amount", "payment_date", "method"], payments)
    write_csv("data/ad_spend.csv", ["date", "channel", "spend", "clicks", "impressions"], ad_spend)

def write_csv(filename, fieldnames, data):
    with open(filename, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            writer.writerow(row)

if __name__ == "__main__":
    generate_datasets()
    print("Successfully generated orders.csv, payments.csv, and ad_spend.csv!")
