"""
Script to generate 500+ realistic transactions with all ML features
For Finly project
"""

import pymysql
import random
from datetime import datetime, timedelta
import json

# ============================================
# CONFIGURATION
# ============================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'finly_user',
    'password': 'Finly2025!',
    'database': 'finly_db'
}

USER_ID = 1  # Your user ID

# ============================================
# DATA FOR GENERATING REALISTIC TRANSACTIONS
# ============================================

# Categories and typical amounts
EXPENSE_CATEGORIES = {
    'Food': {'min': 5, 'max': 50, 'frequency': 0.25},
    'Transportation': {'min': 3, 'max': 30, 'frequency': 0.15},
    'Shopping': {'min': 20, 'max': 200, 'frequency': 0.15},
    'Entertainment': {'min': 10, 'max': 100, 'frequency': 0.10},
    'Healthcare': {'min': 30, 'max': 500, 'frequency': 0.05},
    'Housing': {'min': 50, 'max': 1500, 'frequency': 0.10},
    'Subscriptions': {'min': 5, 'max': 50, 'frequency': 0.05},
    'Education': {'min': 20, 'max': 300, 'frequency': 0.05},
    'Gifts': {'min': 10, 'max': 150, 'frequency': 0.05},
    'Other': {'min': 5, 'max': 100, 'frequency': 0.05}
}

INCOME_CATEGORIES = {
    'Salary': {'min': 1000, 'max': 5000, 'frequency': 0.60},
    'Freelance': {'min': 100, 'max': 1000, 'frequency': 0.20},
    'Investments': {'min': 50, 'max': 500, 'frequency': 0.10},
    'Sale': {'min': 20, 'max': 300, 'frequency': 0.05},
    'Bonus': {'min': 200, 'max': 2000, 'frequency': 0.03},
    'Gift': {'min': 20, 'max': 500, 'frequency': 0.02}
}

MOODS = ['happy', 'neutral', 'sad']
MOOD_WEIGHTS = [0.4, 0.4, 0.2]

SOCIAL_CONTEXTS = ['alone', 'friends', 'family', 'partner', 'colleagues']
LOCATION_TYPES = ['home', 'work', 'restaurant', 'mall', 'other']
WEATHER_CONDITIONS = ['sunny', 'cloudy', 'rainy', 'snowy']
HEALTH_STATUSES = ['healthy', 'tired', 'sick', 'stressed']
PURCHASE_TRIGGERS = ['need', 'want', 'social', 'emotional']
INFLUENCE_SOURCES = ['ads', 'friends', 'social_media', 'needs']

# ============================================
# FUNCTION TO GENERATE A REALISTIC TRANSACTION
# ============================================

def generate_transaction(user_id, base_date):
    """Generate a transaction with all ML features"""
    
    # Decide if income or expense (20% income, 80% expense)
    is_income = random.random() < 0.2
    
    if is_income:
        categories = INCOME_CATEGORIES
        transaction_type = 'income'
    else:
        categories = EXPENSE_CATEGORIES
        transaction_type = 'expense'
    
    # Choose category based on frequencies
    category = random.choices(
        list(categories.keys()),
        weights=[cat['frequency'] for cat in categories.values()]
    )[0]
    
    # Random amount within category range
    amount = round(random.uniform(
        categories[category]['min'],
        categories[category]['max']
    ), 2)
    
    # Random date within last 90 days
    days_ago = random.randint(0, 90)
    transaction_date = base_date - timedelta(days=days_ago)
    
    # Add hour variation (more transactions between 10h-22h)
    hour = random.choices(
        range(24),
        weights=[1,1,1,1,1,2,3,5,8,10,10,10,10,8,8,10,10,10,8,8,6,4,3,2]
    )[0]
    transaction_date = transaction_date.replace(hour=hour, minute=random.randint(0, 59))
    
    # Temporal features
    day_of_week = transaction_date.weekday()
    is_weekend = day_of_week >= 5
    is_holiday = False
    
    # Mood (influenced by day and hour)
    if is_weekend:
        mood_weights = [0.6, 0.3, 0.1]  # Happier on weekends
    else:
        mood_weights = MOOD_WEIGHTS
    
    mood = random.choices(MOODS, weights=mood_weights)[0]
    mood_score = {'happy': random.randint(7, 10), 'neutral': random.randint(4, 6), 'sad': random.randint(1, 3)}[mood]
    
    # Location (depends on category)
    if category in ['Food', 'Entertainment']:
        location_type = random.choice(['restaurant', 'mall', 'other'])
    elif category in ['Shopping']:
        location_type = random.choice(['mall', 'other'])
    elif category == 'Housing':
        location_type = 'home'
    else:
        location_type = random.choice(LOCATION_TYPES)
    
    # GPS coordinates (around a city)
    latitude = 45.5017 + random.uniform(-0.1, 0.1)
    longitude = -73.5673 + random.uniform(-0.1, 0.1)
    distance_from_home = random.uniform(0.5, 20.0) if location_type != 'home' else 0.0
    
    # Behavioral data
    is_planned = random.random() < 0.3
    urgency_level = random.randint(1, 10)
    time_to_complete = random.randint(30, 300)
    number_of_edits = random.choices([0, 1, 2, 3], weights=[0.7, 0.2, 0.08, 0.02])[0]
    
    # Trigger depends on mood
    if mood == 'sad':
        purchase_trigger = random.choice(['emotional', 'want'])
    elif mood == 'happy':
        purchase_trigger = random.choice(['want', 'social', 'need'])
    else:
        purchase_trigger = random.choice(PURCHASE_TRIGGERS)
    
    # Physical/Mental state
    energy_level = random.randint(3, 10)
    stress_level = random.randint(1, 10)
    hunger_level = random.randint(1, 10)
    sleep_hours = round(random.uniform(4.0, 10.0), 1)
    
    # Health status influenced by stress and sleep
    if stress_level > 7 or sleep_hours < 6:
        health_status = random.choice(['tired', 'stressed'])
    else:
        health_status = random.choice(['healthy', 'healthy', 'healthy', 'tired'])
    
    # Social context
    social_context = random.choice(SOCIAL_CONTEXTS)
    social_pressure_level = random.randint(1, 10)
    was_influenced = random.random() < 0.3
    influence_source = random.choice(INFLUENCE_SOURCES)
    
    # Environmental data
    weather_condition = random.choice(WEATHER_CONDITIONS)
    temperature = random.uniform(15, 30) if weather_condition in ['sunny', 'cloudy'] else random.uniform(-5, 15)
    humidity = random.uniform(30, 80)
    
    # Season
    month = transaction_date.month
    if month in [3, 4, 5]:
        season = 'spring'
    elif month in [6, 7, 8]:
        season = 'summer'
    elif month in [9, 10, 11]:
        season = 'fall'
    else:
        season = 'winter'
    
    # Device context
    device_type = 'mobile'
    battery_level = random.randint(20, 100)
    screen_brightness = random.randint(30, 100)
    number_of_apps_open = random.randint(1, 10)
    
    # Engagement
    completed_all_steps = random.random() < 0.8
    data_completeness = random.randint(60, 100)
    
    return {
        'user_id': user_id,
        'type': transaction_type,
        'amount': amount,
        'category': category,
        'description': f'{transaction_type.title()} - {category}',
        'date': transaction_date,
        'mood': mood,
        'mood_score': mood_score,
        'latitude': round(latitude, 6),
        'longitude': round(longitude, 6),
        'location_type': location_type,
        'distance_from_home': round(distance_from_home, 2),
        'is_planned': is_planned,
        'urgency_level': urgency_level,
        'energy_level': energy_level,
        'stress_level': stress_level,
        'hunger_level': hunger_level,
        'sleep_hours': sleep_hours,
        'health_status': health_status,
        'social_context': social_context,
        'social_pressure_level': social_pressure_level,
        'was_influenced': was_influenced,
        'influence_source': influence_source,
        'weather_condition': weather_condition,
        'temperature': round(temperature, 1),
        'humidity': round(humidity, 1)
    }


# ============================================
# MAIN FUNCTION
# ============================================

def main():
    print("="*60)
    print("GENERATING 500+ TRANSACTIONS FOR FINLY")
    print("="*60)
    
    # Connect to database
    print("\nConnecting to MySQL...")
    try:
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        print("Connected to MySQL successfully!")
    except Exception as e:
        print(f"Connection error: {e}")
        return
    
    # Base date (today)
    base_date = datetime.now()
    
    # Generate 500 transactions
    num_transactions = 500
    print(f"\nGenerating {num_transactions} transactions...")
    
    transactions = []
    for i in range(num_transactions):
        transaction = generate_transaction(USER_ID, base_date)
        transactions.append(transaction)
        
        if (i + 1) % 100 == 0:
            print(f"  {i + 1} transactions generated...")
    
    print(f"{num_transactions} transactions generated successfully!\n")
    
    # Insert into database
    print("Inserting into MySQL...")
    
    insert_query = """
    INSERT INTO transactions (
        user_id, type, amount, category, description, date,
        mood, mood_score,
        latitude, longitude, location_type, distance_from_home,
        is_planned, urgency_level,
        energy_level, stress_level, hunger_level, sleep_hours, health_status,
        social_context, social_pressure_level, was_influenced, influence_source,
        weather_condition, temperature, humidity
    ) VALUES (
        %(user_id)s, %(type)s, %(amount)s, %(category)s, %(description)s, %(date)s,
        %(mood)s, %(mood_score)s,
        %(latitude)s, %(longitude)s, %(location_type)s, %(distance_from_home)s,
        %(is_planned)s, %(urgency_level)s,
        %(energy_level)s, %(stress_level)s, %(hunger_level)s, %(sleep_hours)s, %(health_status)s,
        %(social_context)s, %(social_pressure_level)s, %(was_influenced)s, %(influence_source)s,
        %(weather_condition)s, %(temperature)s, %(humidity)s
    )
    """
    
    try:
        inserted = 0
        for transaction in transactions:
            cursor.execute(insert_query, transaction)
            inserted += 1
            
            if inserted % 100 == 0:
                print(f"  {inserted} transactions inserted...")
        
        connection.commit()
        print(f"All transactions inserted successfully!\n")
        
    except Exception as e:
        print(f"Insertion error: {e}")
        connection.rollback()
        cursor.close()
        connection.close()
        return
    
    # Statistics
    print("="*60)
    print("GENERATED DATA STATISTICS")
    print("="*60)
    
    cursor.execute(f"SELECT type, COUNT(*) FROM transactions WHERE user_id = {USER_ID} GROUP BY type")
    for row in cursor.fetchall():
        print(f"  {row[0].upper()}: {row[1]} transactions")
    
    cursor.execute(f"SELECT type, SUM(amount) FROM transactions WHERE user_id = {USER_ID} GROUP BY type")
    for row in cursor.fetchall():
        print(f"  Total {row[0]}: ${row[1]:.2f}")
    
    print("\nTop 5 expense categories:")
    cursor.execute(f"""
        SELECT category, COUNT(*), SUM(amount) 
        FROM transactions 
        WHERE user_id = {USER_ID} AND type = 'expense'
        GROUP BY category 
        ORDER BY SUM(amount) DESC 
        LIMIT 5
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]} transactions, ${row[2]:.2f}")
    
    print("\nDistribution by mood:")
    cursor.execute(f"""
        SELECT mood, COUNT(*), SUM(amount) 
        FROM transactions 
        WHERE user_id = {USER_ID} AND type = 'expense'
        GROUP BY mood
    """)
    for row in cursor.fetchall():
        print(f"  {row[0].upper()}: {row[1]} transactions, ${row[2]:.2f}")
    
    cursor.close()
    connection.close()
    
    print("\n" + "="*60)
    print("GENERATION COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("\nNext steps:")
    print("  1. Restart your Flutter app")
    print("  2. You will see all new transactions")
    print("  3. Insights will be much more accurate!")
    print("\nReady for STEP 3: Machine Learning!\n")


if __name__ == "__main__":
    main()
