import sqlite3
import os
from datetime import datetime

DATABASE_PATH = 'tamil_practice.db'

def init_database():
    """Initialize the database with required tables"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Create words table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS words (
            id INTEGER PRIMARY KEY,
            tamil TEXT NOT NULL,
            english TEXT NOT NULL,
            pronunciation TEXT NOT NULL,
            ipa TEXT,
            difficulty_level INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create user_progress table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word_id INTEGER,
            practice_date DATE,
            score INTEGER,
            attempts INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (word_id) REFERENCES words (id)
        )
    ''')
    
    # Create daily_stats table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            practice_date DATE UNIQUE,
            words_practiced INTEGER DEFAULT 0,
            total_score INTEGER DEFAULT 0,
            total_attempts INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert sample words if table is empty
    cursor.execute('SELECT COUNT(*) FROM words')
    if cursor.fetchone()[0] == 0:
        sample_words = [
            (1, 'வணக்கம்', 'Hello', 'Vanakkam', 'væɳɖkːæm', 1),
            (2, 'நன்றி', 'Thank you', 'Nandri', 'nænðri', 1),
            (3, 'அம்மா', 'Mother', 'Amma', 'æmːæ', 1),
            (4, 'அப்பா', 'Father', 'Appa', 'æpːæ', 1),
            (5, 'தண்ணீர்', 'Water', 'Thanneer', 't̪æɳːi:r', 1),
            (6, 'சாப்பாடு', 'Food', 'Saappadu', 'sa:pːa:ɖu', 2),
            (7, 'வீடு', 'House', 'Veedu', 'vi:ɖu', 1),
            (8, 'பள்ளி', 'School', 'Palli', 'pælli', 2),
            (9, 'நண்பன்', 'Friend', 'Nanban', 'næɳbæn', 2),
            (10, 'புத்தகம்', 'Book', 'Puthagam', 'put̪t̪ægæm', 2)
        ]
        
        cursor.executemany('''
            INSERT INTO words (id, tamil, english, pronunciation, ipa, difficulty_level) 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_words)
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")

def get_all_words():
    """Get all words from database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM words ORDER BY difficulty_level, id')
    words = cursor.fetchall()
    
    conn.close()
    
    # Convert to list of dictionaries
    word_list = []
    for word in words:
        word_list.append({
            'id': word[0],
            'tamil': word[1],
            'english': word[2],
            'pronunciation': word[3],
            'ipa': word[4],
            'difficulty_level': word[5]
        })
    
    return word_list

def save_progress(word_id, score):
    """Save user's practice progress"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    today = datetime.now().date()
    
    # Save individual progress
    cursor.execute('''
        INSERT INTO user_progress (word_id, practice_date, score) 
        VALUES (?, ?, ?)
    ''', (word_id, today, score))
    
    # Update daily stats
    cursor.execute('''
        INSERT OR REPLACE INTO daily_stats (practice_date, words_practiced, total_score, total_attempts)
        VALUES (?, 
                COALESCE((SELECT words_practiced FROM daily_stats WHERE practice_date = ?), 0) + 1,
                COALESCE((SELECT total_score FROM daily_stats WHERE practice_date = ?), 0) + ?,
                COALESCE((SELECT total_attempts FROM daily_stats WHERE practice_date = ?), 0) + 1
        )
    ''', (today, today, today, score, today))
    
    conn.commit()
    conn.close()

def get_daily_stats():
    """Get today's practice statistics"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    today = datetime.now().date()
    cursor.execute('''
        SELECT words_practiced, total_score, total_attempts 
        FROM daily_stats 
        WHERE practice_date = ?
    ''', (today,))
    
    stats = cursor.fetchone()
    conn.close()
    
    if stats:
        return {
            'words_practiced': stats[0],
            'average_score': round(stats[1] / stats[2]) if stats[2] > 0 else 0,
            'total_attempts': stats[2]
        }
    else:
        return {
            'words_practiced': 0,
            'average_score': 0,
            'total_attempts': 0
        }

if __name__ == '__main__':
    # Test the database
    init_database()
    words = get_all_words()
    print(f"📚 Total words in database: {len(words)}")
    print("🔤 Sample words:")
    for word in words[:3]:
        print(f"   {word['tamil']} ({word['english']})")