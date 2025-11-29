import sqlite3
import asyncio
from datetime import datetime
from telethon import TelegramClient
from telethon.tl.types import Message

# Ma'lumotlar bazasini sozlash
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

# Xabarni bazaga saqlash
def save_message(chat_id, chat_name, sender_id, sender_name, message_text, message_type):
    conn = sqlite3.connect('userbot_data.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO messages 
        (chat_id, chat_name, sender_id, sender_name, message_text, timestamp, message_type)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (chat_id, chat_name, sender_id, sender_name, message_text, 
          datetime.now().isoformat(), message_type))
    
    conn.commit()
    conn.close()

# Xabarlarni tahlil qilish
def analyze_message(text):
    urgent_keywords = ['urgently', 'havf', 'shoshiling', 'shoshilish', 'darhol', 'tez', 'hozir']
    time_keywords = ['ertaga', 'bugun', 'kecha', 'soat', 'vaqt', 'kechikdim', 'muddat', 'deadline']
    task_keywords = ['qilish', 'bajarish', 'tayyorlash', 'topshirish', 'yuborish', 'kelsin', 'qatnashish']
    
    analysis = {
        'has_urgent': any(keyword in text.lower() for keyword in urgent_keywords),
        'has_time_info': any(keyword in text.lower() for keyword in time_keywords),
        'has_task': any(keyword in text.lower() for keyword in task_keywords)
    }
    
    return analysis

# Asosiy bot funksiyasi
async def main():
    # API kalitlaringizni kiriting
    api_id = input("API ID kiriting: ")
    api_hash = input("API hash kiriting: ")
    phone = input("Telefon raqamingizni kiriting (+998...): ")
    
    # Botni sozlash
    client = TelegramClient('session_name', api_id, api_hash)
    
    @client.on(events.NewMessage)
    async def handle_new_message(event):
        message = event.message
        
        # Xabarni tahlil qilish
        analysis = analyze_message(message.text or "")
        
        # Xabarni bazaga saqlash
        save_message(
            chat_id=event.chat_id,
            chat_name=event.chat.title if event.chat else "Unknown",
            sender_id=message.sender_id,
            sender_name=getattr(message.sender, 'first_name', 'Unknown'),
            message_text=message.text or "",
            message_type='new'
        )
        
        print(f"Yangi xabar: {message.text}")
        print(f"Tahlil: Joriy={analysis['has_urgent']}, Vaqt={analysis['has_time_info']}, Vazifa={analysis['has_task']}")
    
    @client.on(events.MessageEdited)
    async def handle_edited_message(event):
        message = event.message
        
        # Tahrirlangan xabarni bazaga saqlash
        save_message(
            chat_id=event.chat_id,
            chat_name=event.chat.title if event.chat else "Unknown",
            sender_id=message.sender_id,
            sender_name=getattr(message.sender, 'first_name', 'Unknown'),
            message_text=f"ESKIRGAN: {event.message.text or ''}",
            message_type='edited'
        )
        
        print(f"Xabar tahrirlangan: {message.text}")
    
    @client.on(events.MessageDeleted)
    async def handle_deleted_message(event):
        # O'chirilgan xabarlarni bazaga saqlash (faqat agar ular bazada mavjud bo'lsa)
        print(f"Xabar o'chirildi: {event.deleted_ids}")
        
        # Eslatma: Telethon o'chirilgan xabarlarni to'liq olish qiyin
        # Buning uchun xabarlarni oldindan saqlash kerak
    
    # Ma'lumotlar bazasini sozlash
    setup_database()
    
    # Botga ulanish
    await client.start(phone)
    print("UserBot ishga tushdi. Xabarlarni kuzatish boshlandi...")
    
    # Xabarlarni kuzatish
    await client.run_until_disconnected()

# Telethon events import qilish uchun
from telethon import events

if __name__ == "__main__":
    with sqlite3.connect('userbot_data.db') as conn:
        pass  # Ma'lumotlar bazasini yaratish uchun
    
    asyncio.run(main())