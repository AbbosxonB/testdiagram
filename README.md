# Telegram UserBot Observer

Bu loyiha Telegram UserBot yordamida guruhlaringizdagi xabarlarni kuzatib, ularni SQLite ma'lumotlar bazasiga saqlaydi va tahlil qiladi.

## Foydalanish

1. **Telegram API kalitlaringizni oling:**
   - https://my.telegram.org saytiga kiring
   - Yangi ilova yarating
   - `api_id` va `api_hash` kalitlarini oling

2. **Skriptni ishga tushiring:**
   ```bash
   python telegram_userbot.py
   ```

3. **So'ralgan ma'lumotlarni kiriting:**
   - API ID
   - API hash
   - Telefon raqamingiz (+998... formatda)

4. **Ilovaga kirish uchun SMS yoki kod orqali autentifikatsiya qiling**

## Xususiyatlar

- Yangi xabarlarni kuzatish
- Tahrirlangan xabarlarni aniqlash
- Xabarlarni tahlil qilish (joriylik, vaqt, vazifa)
- Ma'lumotlarni SQLite bazasiga saqlash

## Ma'lumotlar bazasi strukturasi

`messages` jadvali:

- `id`: Xabarni identifikatori
- `chat_id`: Guruh identifikatori
- `chat_name`: Guruh nomi
- `sender_id`: Yuboruvchi identifikatori
- `sender_name`: Yuboruvchi nomi
- `message_text`: Xabar matni
- `timestamp`: Vaqt belgisi
- `message_type`: Xabar turi ('new', 'edited', 'deleted')

## Tahlil qilingan parametrlar

- `has_urgent`: Xabarda joriylik so'zlari mavjudligi
- `has_time_info`: Xabarda vaqt haqida ma'lumot mavjudligi
- `has_task`: Xabarda vazifa topshirilganligi