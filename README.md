# University Administration Telegram Bot

A complete, production-ready Telegram bot for university administration that handles student verification, inquiry routing, and admin management.

## Features

- **User Identification System**: Student verification via ID and passport, guest registration
- **Smart Inquiry Routing**: Dynamic departments and request types
- **Multi-Language Support**: Uzbek, Russian, English
- **Admin Management**: Full admin panel with statistics and student data updates
- **Google Sheets Integration**: Efficient student data verification with caching
- **SQLite Database**: Fast local storage for all operations

## Requirements

- Python 3.12+
- Telegram Bot Token
- Google Sheets Service Account Credentials

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd university-admin-bot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
```

4. Configure your `.env` file with:
   - Telegram Bot Token
   - Google Sheets credentials
   - University name

## Configuration

### Telegram Bot Setup

1. Create a new bot with [@BotFather](https://t.me/BotFather) on Telegram
2. Get your bot token and add it to the `.env` file

### Google Sheets Setup

1. Create a Google Sheets spreadsheet with student data
2. Create a Google Cloud Service Account
3. Download the JSON credentials file
4. Share your Google Sheet with the service account email
5. Add the spreadsheet ID and credentials path to `.env`

The student data sheet should have the following columns:
- `student_id`
- `passport_series` 
- `full_name`
- `email`
- `phone`
- `department`
- `year`

## Usage

### Running the Bot

```bash
python bot.py
```

### Commands

- `/start` - Start the bot and begin registration
- `/admin` - Access admin panel (for authorized users)
- `/update` - Update student data from Google Sheets (admin only)
- `/help` - Show help information

### Admin Panel Features

- View all inquiries with filtering
- Manage departments (enable/disable)
- Update student data from Google Sheets
- View statistics and user counts
- Direct response to user inquiries

## Architecture

### Database Schema

The bot uses SQLite with the following tables:

1. **users** - Stores user information (Telegram ID, name, phone, student details, language)
2. **departments** - Available departments in the university
3. **request_types** - Types of requests per department (configurable)
4. **inquiries** - User inquiries with status tracking
5. **admin_users** - Authorized admin users
6. **student_cache** - Cached student data for fast verification

### Key Components

1. **Database Module** - Handles all database operations
2. **Google Sheets Integration** - Fetches and caches student data
3. **Localization Module** - Multi-language support
4. **Bot Module** - Main bot logic and state management

## Performance Optimizations

- Student verification operates on cached data for < 0.1s response time
- All request types are configurable via database (no hardcoding)
- Efficient query design for handling 3000+ concurrent users

## Security

- Service account authentication for Google Sheets
- No user authentication required (uses Telegram IDs)
- Environment variables for sensitive data
- Admin access control

## Error Handling

- Comprehensive error handling with retry mechanisms
- Logging for debugging and monitoring
- Graceful degradation when services are unavailable

## Deployment

### Production Deployment

For production deployment, use a process manager like `systemd` or `supervisor`:

```bash
# Create a systemd service file
sudo nano /etc/systemd/system/university-bot.service
```

Example service file:
```ini
[Unit]
Description=University Administration Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/bot
ExecStart=/usr/bin/python3 bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl enable university-bot
sudo systemctl start university-bot
```

### Environment Setup for Production

- Use a dedicated server or cloud instance
- Set up SSL for webhook if using webhooks instead of polling
- Configure proper logging and monitoring
- Set up regular database backups

## Customization

### Adding New Departments

Departments and request types are stored in the database and can be added without code changes:

1. Add new department to the `departments` table
2. Add request types to the `request_types` table linked to the department

### Language Support

To add a new language:
1. Add language entries to the `Localization` class
2. Update all message dictionaries with the new language code

### Request Types

Request types are fully configurable via the database, allowing admins to add new types without code changes.

## Troubleshooting

### Common Issues

1. **Google Sheets Access**: Ensure the service account has read access to the spreadsheet
2. **Bot Token**: Verify the token is correct and the bot is active
3. **Database Permissions**: Ensure the application has write access to the database file

### Logging

Check logs for errors:
```bash
tail -f logs/bot.log
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.