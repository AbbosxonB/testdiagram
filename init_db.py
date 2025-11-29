import sqlite3
from datetime import datetime

def setup_database():
    conn = sqlite3.connect('userbot_data.db')
    cursor = conn.cursor()
    
    # Xabarlarni saqlash uchun jadval
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER,
            chat_name TEXT,
            sender_id INTEGER,
            sender_name TEXT,
            message_text TEXT,
            timestamp TEXT,
            message_type TEXT  -- 'new', 'edited', 'deleted'
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Ma'lumotlar bazasi yaratildi: userbot_data.db")

if __name__ == "__main__":
    setup_database()