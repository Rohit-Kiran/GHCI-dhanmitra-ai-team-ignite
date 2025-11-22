"""
Insert mock transaction data into MySQL database
"""
import sys
from datetime import datetime, timedelta
from app import create_app
from app.db import db
from app.models import Transaction, Prediction

app = create_app()

mock_data = [
    {
        'raw_description': 'SWIGGY INSTAMART BANGALORE',
        'amount': 1245.50,
        'category': 'Groceries',
        'confidence': 0.92,
        'days_ago': 2
    },
    {
        'raw_description': 'NETFLIX.COM SUBSCRIPTION',
        'amount': 799.00,
        'category': 'Entertainment',
        'confidence': 0.98,
        'days_ago': 3
    },
    {
        'raw_description': 'INDIAN OIL PETROL PUMP',
        'amount': 2500.00,
        'category': 'Fuel',
        'confidence': 0.99,
        'days_ago': 4
    },
    {
        'raw_description': 'ZOMATO FOOD ORDER',
        'amount': 685.00,
        'category': 'Dining',
        'confidence': 0.95,
        'days_ago': 5
    },
    {
        'raw_description': 'APOLLO PHARMACY MEDICINES',
        'amount': 1850.00,
        'category': 'Healthcare',
        'confidence': 0.97,
        'days_ago': 6
    },
    {
        'raw_description': 'AMAZON.IN SHOPPING',
        'amount': 3499.00,
        'category': 'Shopping',
        'confidence': 0.89,
        'days_ago': 7
    },
    {
        'raw_description': 'MAKEMYTRIP FLIGHT BOOKING',
        'amount': 8750.00,
        'category': 'Travel',
        'confidence': 0.96,
        'days_ago': 8
    },
    {
        'raw_description': 'ELECTRICITY BILL PAYMENT',
        'amount': 2340.00,
        'category': 'Utilities',
        'confidence': 0.99,
        'days_ago': 9
    },
    {
        'raw_description': 'STARBUCKS COFFEE',
        'amount': 450.00,
        'category': 'Dining',
        'confidence': 0.93,
        'days_ago': 10
    },
    {
        'raw_description': 'BIGBASKET GROCERY DELIVERY',
        'amount': 3250.00,
        'category': 'Groceries',
        'confidence': 0.94,
        'days_ago': 11
    },
    {
        'raw_description': 'UBER RIDE',
        'amount': 245.00,
        'category': 'Travel',
        'confidence': 0.91,
        'days_ago': 12
    },
    {
        'raw_description': 'FLIPKART ONLINE SHOPPING',
        'amount': 2899.00,
        'category': 'Shopping',
        'confidence': 0.88,
        'days_ago': 13
    },
    {
        'raw_description': 'GYM MEMBERSHIP RENEWAL',
        'amount': 5000.00,
        'category': 'Healthcare',
        'confidence': 0.85,
        'days_ago': 14
    },
    {
        'raw_description': 'DOMINOS PIZZA DELIVERY',
        'amount': 899.00,
        'category': 'Dining',
        'confidence': 0.96,
        'days_ago': 15
    },
    {
        'raw_description': 'RELIANCE DIGITAL ELECTRONICS',
        'amount': 12999.00,
        'category': 'Shopping',
        'confidence': 0.90,
        'days_ago': 16
    },
    {
        'raw_description': 'SPOTIFY PREMIUM SUBSCRIPTION',
        'amount': 119.00,
        'category': 'Entertainment',
        'confidence': 0.97,
        'days_ago': 17
    },
    {
        'raw_description': 'WATER BILL PAYMENT',
        'amount': 580.00,
        'category': 'Utilities',
        'confidence': 0.98,
        'days_ago': 18
    },
    {
        'raw_description': 'BOOKMYSHOW MOVIE TICKETS',
        'amount': 1200.00,
        'category': 'Entertainment',
        'confidence': 0.95,
        'days_ago': 19
    },
    {
        'raw_description': 'MCDONALDS FOOD',
        'amount': 550.00,
        'category': 'Dining',
        'confidence': 0.94,
        'days_ago': 20
    },
    {
        'raw_description': 'OLA CAB SERVICE',
        'amount': 320.00,
        'category': 'Travel',
        'confidence': 0.92,
        'days_ago': 21
    }
]

def insert_mock_data():
    with app.app_context():
        try:
            print("🚀 Starting mock data insertion...")
            
            # Clear existing test data (optional)
            existing_count = Transaction.query.filter_by(user_id='user_001').count()
            print(f"📊 Found {existing_count} existing transactions for user_001")
            
            inserted = 0
            for item in mock_data:
                # Calculate transaction date
                transaction_date = datetime.now() - timedelta(days=item['days_ago'])
                
                # Check if similar transaction already exists
                existing = Transaction.query.filter_by(
                    user_id='user_001',
                    raw_description=item['raw_description']
                ).first()
                
                if existing:
                    print(f"⏭️  Skipping duplicate: {item['raw_description']}")
                    continue
                
                # Create transaction
                transaction = Transaction(
                    user_id='user_001',
                    raw_description=item['raw_description'],
                    cleaned_description=item['raw_description'].lower(),
                    amount=item['amount'],
                    currency='INR',
                    transaction_date=transaction_date,
                    source='mock_data'
                )
                
                db.session.add(transaction)
                db.session.flush()  # Get the transaction ID
                
                # Create prediction
                prediction = Prediction(
                    transaction_id=transaction.id,
                    predicted_category=item['category'],
                    confidence=item['confidence'],
                    explanation=f"Highly confident this is {item['category']} based on keywords.",
                    model_version='1.0.0'
                )
                
                db.session.add(prediction)
                inserted += 1
                print(f"✅ Inserted: {item['raw_description']} → {item['category']}")
            
            db.session.commit()
            print(f"\n🎉 Successfully inserted {inserted} transactions into MySQL!")
            print(f"📍 Database: dhanmitra")
            print(f"📍 Tables: transactions, predictions")
            print(f"📍 User ID: user_001")
            
            # Show summary
            total = Transaction.query.filter_by(user_id='user_001').count()
            print(f"\n📊 Total transactions for user_001: {total}")
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error: {e}")
            sys.exit(1)

if __name__ == '__main__':
    insert_mock_data()
