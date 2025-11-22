"""
Load Demo Data into Database
Populates the database with rich transaction data for demo purposes
"""

import sys
import os
from datetime import datetime, timedelta
import random

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from app.db import db
from app.models import Transaction, Prediction, Category
from decimal import Decimal


def clear_existing_data():
    """Clear existing transactions and predictions"""
    print("🗑️  Clearing existing data...")
    with app.app_context():
        Prediction.query.delete()
        Transaction.query.delete()
        db.session.commit()
    print("✅ Existing data cleared")


def load_demo_data():
    """Load comprehensive demo data"""
    print("📊 Loading demo data...")
    
    with app.app_context():
        # Get all categories
        categories = {cat.name: cat for cat in Category.query.all()}
        
        # Demo transactions data
        demo_transactions = [
            # Groceries
            ("SWIGGY INSTAMART BANGALORE", 1245.50, "Groceries", 0.92, "swiggy, instamart"),
            ("BIGBASKET ORDER #12345", 2340.00, "Groceries", 0.89, "bigbasket"),
            ("DMART BANGALORE", 1567.80, "Groceries", 0.91, "dmart"),
            ("RELIANCE FRESH", 892.30, "Groceries", 0.88, "reliance, fresh"),
            ("MORE SUPERMARKET", 1123.50, "Groceries", 0.87, "more, supermarket"),
            
            # Dining
            ("SWIGGY FOOD ORDER", 456.00, "Dining", 0.94, "swiggy, food"),
            ("ZOMATO RESTAURANT", 789.50, "Dining", 0.93, "zomato, restaurant"),
            ("STARBUCKS COFFEE", 385.00, "Dining", 0.90, "starbucks, coffee"),
            ("DOMINOS PIZZA", 599.00, "Dining", 0.91, "dominos, pizza"),
            ("MCDONALDS", 450.50, "Dining", 0.89, "mcdonalds"),
            ("BURGER KING", 320.00, "Dining", 0.88, "burger, king"),
            ("CAFE COFFEE DAY", 275.00, "Dining", 0.86, "cafe, coffee"),
            
            # Entertainment
            ("NETFLIX.COM SUBSCRIPTION", 799.00, "Entertainment", 0.95, "netflix, subscription"),
            ("AMAZON PRIME VIDEO", 299.00, "Entertainment", 0.94, "amazon, prime, video"),
            ("SPOTIFY PREMIUM", 119.00, "Entertainment", 0.93, "spotify, premium"),
            ("BOOKMYSHOW TICKETS", 650.00, "Entertainment", 0.90, "bookmyshow, tickets"),
            ("PVR CINEMAS", 800.00, "Entertainment", 0.91, "pvr, cinemas"),
            
            # Fuel
            ("INDIAN OIL PETROL PUMP", 2500.00, "Fuel", 0.93, "indian, oil, petrol"),
            ("HP PETROL PUMP BANGALORE", 2200.00, "Fuel", 0.92, "hp, petrol"),
            ("BHARAT PETROLEUM", 1800.00, "Fuel", 0.91, "bharat, petroleum"),
            
            # Healthcare
            ("APOLLO PHARMACY", 567.00, "Healthcare", 0.89, "apollo, pharmacy"),
            ("MEDLIFE MEDICINES", 890.50, "Healthcare", 0.88, "medlife, medicines"),
            ("PRACTO CONSULTATION", 500.00, "Healthcare", 0.87, "practo, consultation"),
            
            # Shopping
            ("AMAZON.IN ORDER", 3456.00, "Shopping", 0.86, "amazon, order"),
            ("FLIPKART PURCHASE", 2890.00, "Shopping", 0.85, "flipkart, purchase"),
            ("MYNTRA FASHION", 1999.00, "Shopping", 0.84, "myntra, fashion"),
            ("AJIO CLOTHING", 2456.00, "Shopping", 0.83, "ajio, clothing"),
            
            # Travel
            ("UBER RIDE", 234.50, "Travel", 0.90, "uber, ride"),
            ("OLA CABS", 189.00, "Travel", 0.89, "ola, cabs"),
            ("RAPIDO BIKE", 67.00, "Travel", 0.88, "rapido, bike"),
            ("IRCTC TRAIN TICKET", 1245.00, "Travel", 0.92, "irctc, train, ticket"),
            ("MAKEMYTRIP FLIGHT", 8900.00, "Travel", 0.91, "makemytrip, flight"),
            
            # Utilities
            ("BESCOM ELECTRICITY BILL", 1567.00, "Utilities", 0.87, "bescom, electricity, bill"),
            ("JIO RECHARGE", 399.00, "Utilities", 0.90, "jio, recharge"),
            ("AIRTEL POSTPAID", 599.00, "Utilities", 0.89, "airtel, postpaid"),
            
            # Bills & Recharge
            ("DTH RECHARGE TATASKY", 450.00, "Bills & Recharge", 0.88, "dth, recharge, tatasky"),
            ("BSNL BROADBAND", 799.00, "Bills & Recharge", 0.87, "bsnl, broadband"),
            
            # Insurance
            ("LIC PREMIUM PAYMENT", 15000.00, "Insurance", 0.92, "lic, premium, payment"),
            ("HDFC LIFE INSURANCE", 12000.00, "Insurance", 0.91, "hdfc, life, insurance"),
            
            # Education
            ("UDEMY COURSE PURCHASE", 799.00, "Education", 0.86, "udemy, course"),
            ("COURSERA SUBSCRIPTION", 3999.00, "Education", 0.85, "coursera, subscription"),
            
            # Transfer
            ("UPI-JOHN DOE-9876543210", 5000.00, "Transfer", 0.75, "upi, transfer"),
            ("NEFT TRANSFER", 10000.00, "Transfer", 0.76, "neft, transfer"),
        ]
        
        # Get date range for past 30 days
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        transactions_created = []
        
        for idx, (description, amount, category_name, confidence, keywords) in enumerate(demo_transactions):
            # Random date within the past 30 days
            random_days = random.randint(0, 30)
            random_hours = random.randint(8, 22)
            random_minutes = random.randint(0, 59)
            
            transaction_date = start_date + timedelta(days=random_days, hours=random_hours, minutes=random_minutes)
            
            # Create transaction
            transaction = Transaction(
                user_id="1",
                raw_description=description,
                cleaned_description=description.lower().replace('-', ' '),
                amount=Decimal(str(amount)),
                currency="INR",
                transaction_date=transaction_date,
                source="demo"
            )
            
            db.session.add(transaction)
            db.session.flush()  # Get the transaction ID
            
            # Create prediction
            explanation = f"Highly confident this is '{category_name}' based on keywords: {keywords}."
            if confidence < 0.85:
                explanation = f"Likely categorized as '{category_name}' based on keywords: {keywords}."
            
            prediction = Prediction(
                transaction_id=transaction.id,
                predicted_category=category_name,
                confidence=confidence,
                explanation=explanation,
                model_version="1.0.0"
            )
            
            db.session.add(prediction)
            transactions_created.append((transaction.id, description, category_name))
        
        # Commit all transactions and predictions
        db.session.commit()
        
        print(f"\n✅ Successfully created {len(transactions_created)} transactions with predictions")
        
        # Print summary
        print("\n📊 Category Distribution:")
        category_counts = {}
        for _, _, cat in transactions_created:
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"  {cat}: {count} transactions")
        
        # Calculate total amount
        total_amount = sum(amount for _, amount, _, _, _ in demo_transactions)
        print(f"\n💰 Total Demo Amount: ₹{total_amount:,.2f}")
        
        return len(transactions_created)


if __name__ == "__main__":
    print("🚀 Starting demo data load...\n")
    
    # Ask for confirmation
    response = input("This will clear existing data and load demo data. Continue? (yes/no): ")
    
    if response.lower() in ['yes', 'y']:
        clear_existing_data()
        count = load_demo_data()
        print(f"\n🎉 Demo data load complete! Created {count} transactions.")
        print("\n🔄 Please refresh your frontend to see the new data.")
    else:
        print("❌ Operation cancelled.")
