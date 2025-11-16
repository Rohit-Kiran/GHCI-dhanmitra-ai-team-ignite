"""
Database Management Script
Initialize and manage database
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app import app, db
from app.models import Category
import json


def init_database():
    """Initialize database tables"""
    print("🔧 Initializing database...")
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database tables created")


def seed_categories():
    """Seed default categories"""
    print("🌱 Seeding categories...")
    
    # Default categories from the DhanMitra project
    default_categories = [
        {'name': 'Food & Dining', 'description': 'Restaurants, cafes, food delivery'},
        {'name': 'Transportation', 'description': 'Fuel, public transport, ride-sharing'},
        {'name': 'Shopping', 'description': 'Retail purchases, online shopping'},
        {'name': 'Entertainment', 'description': 'Movies, games, streaming services'},
        {'name': 'Bills & Utilities', 'description': 'Electricity, water, internet, phone'},
        {'name': 'Healthcare', 'description': 'Pharmacy, doctor visits, health insurance'},
        {'name': 'Education', 'description': 'Tuition, books, courses'},
        {'name': 'Travel', 'description': 'Hotels, flights, vacation expenses'},
        {'name': 'Groceries', 'description': 'Supermarkets, grocery stores'},
        {'name': 'Personal Care', 'description': 'Salon, spa, beauty products'},
        {'name': 'Investments', 'description': 'Stocks, mutual funds, savings'},
        {'name': 'Insurance', 'description': 'Life, health, vehicle insurance'},
        {'name': 'Others', 'description': 'Miscellaneous expenses'}
    ]
    
    with app.app_context():
        # Check if categories already exist
        existing_count = Category.query.count()
        
        if existing_count > 0:
            print(f"⚠️  Categories already exist ({existing_count} found). Skipping seed.")
            return
        
        # Add categories
        for cat_data in default_categories:
            category = Category(
                name=cat_data['name'],
                description=cat_data['description']
            )
            db.session.add(category)
        
        db.session.commit()
        print(f"✅ Seeded {len(default_categories)} categories")


def reset_database():
    """Reset database (drop all tables and recreate)"""
    print("⚠️  RESETTING DATABASE - This will delete all data!")
    
    response = input("Are you sure? Type 'yes' to confirm: ")
    
    if response.lower() != 'yes':
        print("❌ Database reset cancelled")
        return
    
    with app.app_context():
        # Drop all tables
        db.drop_all()
        print("🗑️  Dropped all tables")
        
        # Recreate tables
        db.create_all()
        print("✅ Recreated all tables")
        
        # Seed categories
        seed_categories()


def show_stats():
    """Show database statistics"""
    print("📊 Database Statistics:")
    
    with app.app_context():
        from app.models import Transaction, Prediction, Feedback, TrainingLog, Merchant
        
        stats = {
            'Categories': Category.query.count(),
            'Merchants': Merchant.query.count(),
            'Transactions': Transaction.query.count(),
            'Predictions': Prediction.query.count(),
            'Feedback': Feedback.query.count(),
            'Training Logs': TrainingLog.query.count()
        }
        
        for name, count in stats.items():
            print(f"  {name}: {count}")


def main():
    """Main CLI interface"""
    print("=" * 50)
    print("DhanMitra Database Management")
    print("=" * 50)
    
    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python manage.py init       - Initialize database")
        print("  python manage.py seed       - Seed default categories")
        print("  python manage.py reset      - Reset database (WARNING: deletes all data)")
        print("  python manage.py stats      - Show database statistics")
        print("  python manage.py setup      - Complete setup (init + seed)")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == 'init':
        init_database()
    elif command == 'seed':
        seed_categories()
    elif command == 'reset':
        reset_database()
    elif command == 'stats':
        show_stats()
    elif command == 'setup':
        init_database()
        seed_categories()
        print("\n✅ Database setup completed!")
    else:
        print(f"❌ Unknown command: {command}")
        sys.exit(1)


if __name__ == '__main__':
    main()
