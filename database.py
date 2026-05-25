import sqlite3
import pandas as pd
from datetime import datetime
from pathlib import Path

DB_PATH = "data/sightings.db"

def init_database():
    """Create the database and table if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sightings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            species TEXT NOT NULL,
            category TEXT NOT NULL,
            habitat TEXT,
            confidence TEXT,
            fun_fact TEXT,
            image_path TEXT,
            date_spotted TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database ready!")


def save_sighting(result: dict, image_path: str):
    """Save a new sighting to the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO sightings (species, category, habitat, confidence, fun_fact, image_path, date_spotted)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        result.get('species', 'Unknown'),
        result.get('category', 'Unknown'),
        result.get('habitat', 'Unknown'),
        result.get('confidence', 'Unknown'),
        result.get('fun_fact', 'Unknown'),
        image_path,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    
    conn.commit()
    conn.close()
    print("✅ Sighting saved to database!")


def get_all_sightings():
    """Retrieve all sightings as a pandas DataFrame."""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM sightings", conn)
    conn.close()
    return df


def get_sighting_stats():
    """Show a summary of all sightings."""
    df = get_all_sightings()
    
    if df.empty:
        print("No sightings recorded yet!")
        return
    
    print("\n📊 Your Sighting History:")
    print(f"   Total sightings  : {len(df)}")
    print(f"   Birds spotted    : {len(df[df['category'] == 'Bird'])}")
    print(f"   Insects spotted  : {len(df[df['category'] == 'Insect'])}")
    print(f"\n🦅 Species you've found:")
    print(df[['species', 'category', 'date_spotted']].to_string(index=False))