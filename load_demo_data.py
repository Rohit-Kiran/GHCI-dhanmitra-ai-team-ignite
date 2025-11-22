"""
DhanMitra AI - Rich Demo Data Loader  
Loads 60 diverse transactions for competition demo
"""

import sys
from pathlib import Path
import random
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent))

from app import create_app, db
from app.models import Transaction
from app.services import PredictionService

# 60 diverse transactions across all categories
DEMO_TRANSACTIONS = [
    # Dining (10)
    {"raw_description": "Starbucks Coffee", "amount": 350, "user_id": "user_001"},
    {"raw_description": "Zomato Food Delivery", "amount": 450, "user_id": "user_001"},
    {"raw_description": "Swiggy Restaurant", "amount": 520, "user_id": "user_001"},
    {"raw_description": "McDonalds", "amount": 280, "user_id": "user_001"},
    {"raw_description": "Dominos Pizza", "amount": 650, "user_id": "user_001"},
    {"raw_description": "KFC Meal", "amount": 580, "user_id": "user_001"},
    {"raw_description": "Cafe Coffee Day", "amount": 250, "user_id": "user_001"},
    {"raw_description": "Burger King", "amount": 320, "user_id": "user_001"},
    {"raw_description": "Subway Sandwich", "amount": 280, "user_id": "user_001"},
    {"raw_description": "पिज़्ज़ा हट", "amount": 700, "user_id": "user_001"},
    
    # Groceries (10)
    {"raw_description": "DMart Supermarket", "amount": 2450, "user_id": "user_001"},
    {"raw_description": "BigBasket Grocery", "amount": 1850, "user_id": "user_001"},
    {"raw_description": "Reliance Fresh", "amount": 1320, "user_id": "user_001"},
    {"raw_description": "More Supermarket", "amount": 980, "user_id": "user_001"},
    {"raw_description": "Spencers Retail", "amount": 1650, "user_id": "user_001"},
    {"raw_description": "Blinkit Delivery", "amount": 650, "user_id": "user_001"},
    {"raw_description": "Zepto Quick", "amount": 550, "user_id": "user_001"},
    {"raw_description": "JioMart", "amount": 1890, "user_id": "user_001"},
    {"raw_description": "किराना स्टोर", "amount": 450, "user_id": "user_001"},
    {"raw_description": "Grofers Fresh", "amount": 380, "user_id": "user_001"},
    
    # Shopping (10)
    {"raw_description": "Amazon Shopping", "amount": 3250, "user_id": "user_001"},
    {"raw_description": "Flipkart", "amount": 4500, "user_id": "user_001"},
    {"raw_description": "Myntra Fashion", "amount": 2850, "user_id": "user_001"},
    {"raw_description": "Ajio Online", "amount": 1950, "user_id": "user_001"},
    {"raw_description": "Nykaa Beauty", "amount": 1450, "user_id": "user_001"},
    {"raw_description": "Meesho App", "amount": 850, "user_id": "user_001"},
    {"raw_description": "Snapdeal", "amount": 1250, "user_id": "user_001"},
    {"raw_description": "Shoppers Stop", "amount": 3850, "user_id": "user_001"},
    {"raw_description": "Decathlon Sports", "amount": 2450, "user_id": "user_001"},
    {"raw_description": "H&M Fashion", "amount": 2180, "user_id": "user_001"},
    
    # Travel (10)
    {"raw_description": "Uber Ride", "amount": 650, "user_id": "user_001"},
    {"raw_description": "Ola Cab", "amount": 280, "user_id": "user_001"},
    {"raw_description": "Rapido Bike", "amount": 120, "user_id": "user_001"},
    {"raw_description": "Delhi Metro", "amount": 500, "user_id": "user_001"},
    {"raw_description": "IRCTC Train", "amount": 1850, "user_id": "user_001"},
    {"raw_description": "MakeMyTrip Flight", "amount": 8500, "user_id": "user_001"},
    {"raw_description": "Goibibo Hotel", "amount": 4500, "user_id": "user_001"},
    {"raw_description": "Cleartrip Bus", "amount": 950, "user_id": "user_001"},
    {"raw_description": "RedBus Ticket", "amount": 750, "user_id": "user_001"},
    {"raw_description": "OYO Hotel", "amount": 2250, "user_id": "user_001"},
    
    # Fuel (5)
    {"raw_description": "Indian Oil Petrol", "amount": 2500, "user_id": "user_001"},
    {"raw_description": "HPCL Fuel", "amount": 2200, "user_id": "user_001"},
    {"raw_description": "BPCL Diesel", "amount": 3100, "user_id": "user_001"},
    {"raw_description": "Shell Station", "amount": 1850, "user_id": "user_001"},
    {"raw_description": "पेट्रोल पंप", "amount": 2000, "user_id": "user_001"},
    
    # Entertainment (5)
    {"raw_description": "Netflix", "amount": 799, "user_id": "user_001"},
    {"raw_description": "Amazon Prime", "amount": 299, "user_id": "user_001"},
    {"raw_description": "Hotstar", "amount": 499, "user_id": "user_001"},
    {"raw_description": "Spotify", "amount": 119, "user_id": "user_001"},
    {"raw_description": "BookMyShow", "amount": 650, "user_id": "user_001"},
    
    # Utilities (5)
    {"raw_description": "Electricity Bill", "amount": 1850, "user_id": "user_001"},
    {"raw_description": "Jio Recharge", "amount": 599, "user_id": "user_001"},
    {"raw_description": "Airtel Broadband", "amount": 999, "user_id": "user_001"},
    {"raw_description": "Tata Sky DTH", "amount": 450, "user_id": "user_001"},
    {"raw_description": "Water Bill", "amount": 380, "user_id": "user_001"},
    
    # Healthcare (3)
    {"raw_description": "Apollo Pharmacy", "amount": 850, "user_id": "user_001"},
    {"raw_description": "Practo Doctor", "amount": 500, "user_id": "user_001"},
    {"raw_description": "PharmEasy", "amount": 650, "user_id": "user_001"},
    
    # Education (2)
    {"raw_description": "Udemy Course", "amount": 1499, "user_id": "user_001"},
    {"raw_description": "Coursera", "amount": 3999, "user_id": "user_001"},
]

def load_demo_data():
    print("=" * 80)
    print("DhanMitra AI - Loading Demo Data")
    print("=" * 80)
    
    app = create_app()
    
    with app.app_context():
        print(f"\n📊 Loading {len(DEMO_TRANSACTIONS)} transactions...")
        
        base_date = datetime.now() - timedelta(days=30)
        success = 0
        cats = {}
        
        for i, t in enumerate(DEMO_TRANSACTIONS, 1):
            try:
                transaction = Transaction(
                    user_id=t['user_id'],
                    raw_description=t['raw_description'],
                    amount=float(t['amount']),
                    currency='INR',
                    transaction_date=base_date + timedelta(days=random.randint(0, 30))
                )
                
                db.session.add(transaction)
                db.session.flush()
                
                # Predict category (returns Prediction object)
                prediction = PredictionService.predict_category(transaction)
                
                cat = prediction.predicted_category  # It's a string
                cats[cat] = cats.get(cat, 0) + 1
                success += 1
                print(f"  ✅ [{i:2d}] {t['raw_description'][:35]:35s} → {cat}")
                
            except Exception as e:
                print(f"  ❌ [{i:2d}] Error: {e}")
                db.session.rollback()
                continue
        
        db.session.commit()
        
        print("\n" + "=" * 80)
        print(f"✅ Loaded {success}/{len(DEMO_TRANSACTIONS)} transactions")
        print("=" * 80)
        print("\n📈 Categories:")
        for c, n in sorted(cats.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {c:15s}: {n:2d} ({n/success*100:5.1f}%)")
        print("\n" + "=" * 80)

if __name__ == "__main__":
    load_demo_data()
