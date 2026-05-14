# 🚀 Premium Anime File Share Bot

An advanced Telegram bot for secure premium file sharing with streaming capabilities, force subscription, batch sharing, and anti-download protection.

## ✨ Features

### 🔐 Security & Protection
- **Encrypted tokens** for secure file access
- **Anti-download protection** - files can only be viewed/streamed
- **Hidden file origins** - original file IDs obfuscated
- **Temporary links** with auto-expiration
- **Content protection** flags on all media

### 👑 Premium System
- Owner-controlled premium access via `/premium USER_ID [DAYS]`
- Premium expiry support with auto-cleanup
- Premium-only content restrictions
- Premium badge in UI

### 📢 Force Subscription
- Multiple force-sub channel support
- Real-time join verification
- Refresh button for re-check
- Admin-managed channel list

### 📦 Batch Sharing
- `/batch` - quick batch collection
- `/custombatch Title` - custom titled batches
- Batch token generation
- Pagination support

### 📡 Broadcast System
- Send messages to all users
- Broadcast statistics tracking
- Support for all media types

### 👥 Admin System
- Owner can add/remove admins
- Admins can: genlink, batch, broadcast, manage force-sub
- Admin logging to log channel
- User ban/unban support

### 🎯 User Experience
- Beautiful inline keyboard UI (red, blue, green styled)
- Random welcome images (6+ anime wallpapers)
- Attractive premium benefits display
- Interactive settings panel

## 🛠️ Tech Stack

- **Language:** Python 3.11+
- **Framework:** Pyrogram v2 (MTProto + Bot API)
- **Database:** MongoDB (via Motor async driver)
- **Token Security:** JWT + Fernet encryption
- **File Size:** Up to 2GB support
- **Async:** Fully async/await optimized

## 📁 Project Structure

```
premium-file-bot/
│
├── bot/
│   └── client.py          # Bot & MTProto client management
├── config/
│   └── settings.py        # Configuration from environment
├── database/
│   └── db.py              # MongoDB models & operations
├── handlers/
│   ├── start.py           # /start & /help
│   ├── admin.py           # Admin commands
│   ├── links.py           # /genlink & secure links
│   ├── batch.py           # /batch, /custombatch
│   ├── broadcast.py       # /broadcast
│   ├── settings.py        # /settings
│   ├── fsub.py            # /fsub, /rsub
│   ├── media.py           # Media upload handler
│   └── callbacks.py       # Button callback router
├── utils/
│   ├── security.py        # Token generation & validation
│   ├── tokens.py          # JWT & encryption utilities
│   ├── helpers.py         # UI helpers, formatting
│   ├── middleware.py      # Premium & FSub check decorators
│   └── logger.py          # Telegram log channel logger
├── main.py                # Entry point
├── requirements.txt       # Dependencies
├── Procfile               # Railway deployment
├── Dockerfile             # Container build
├── .env.example           # Environment template
└── README.md             # This file
```

## 🚀 Deployment

### Option 1: Railway (Easiest)

1. Push code to GitHub
2. Create new Railway project
3. Connect GitHub repo
4. Add environment variables (see below)
5. Deploy!

### Option 2: Docker

```bash
# Build image
docker build -t premium-file-bot .

# Run
docker run -d \
  --name filebot \
  -e API_ID=your_api_id \
  -e API_HASH=your_api_hash \
  -e BOT_TOKEN=your_token \
  -e MONGO_URI=your_mongo_uri \
  -e OWNER_ID=your_telegram_id \
  -e LOG_CHANNEL=-100channel_id \
  premium-file-bot
```

### Option 3: VPS/Render

```bash
# Clone and setup
git clone <your-repo>
cd premium-file-bot

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your values

# Run
python main.py
```

## 🔧 Configuration

Create a `.env` file with these variables:

| Variable | Description | Required |
|----------|-------------|----------|
| `API_ID` | Telegram API ID | Yes |
| `API_HASH` | Telegram API Hash | Yes |
| `BOT_TOKEN` | BotFather bot token | Yes |
| `OWNER_ID` | Your Telegram User ID | Yes |
| `MONGO_URI` | MongoDB connection string | Yes |
| `LOG_CHANNEL` | Channel ID for logs | Yes |
| `BOT_USERNAME` | Bot username (without @) | No |
| `REDIS_URL` | Redis URL for caching | Optional |

### 📝 Getting Credentials

1. **API_ID & API_HASH**
   - Go to https://my.telegram.org
   - Login with your phone
   - Create a new "Bot" application
   - Copy API_ID and API_HASH

2. **BOT_TOKEN**
   - Talk to @BotFather on Telegram
   - /newbot → name → username
   - Copy the token

3. **OWNER_ID**
   - Talk to @userinfobot
   - Copy your numeric ID

4. **MONGO_URI**
   - Create free cluster at https://cloud.mongodb.com
   - Create database user
   - Get connection string
   - Format: `mongodb+srv://user:pass@cluster.mongodb.net/dbname`

5. **LOG_CHANNEL**
   - Create a private channel
   - Add bot as admin
   - Get channel ID (use @getidsbot or similar)

## 📖 Bot Commands

### User Commands
- `/start` - Start bot with welcome message
- `/help` - Show help

### Premium Commands
- `/premium USER_ID [DAYS]` - Give premium (owner only)
- `/addadmin USER_ID` - Add admin (owner only)

### Admin Commands
- `/genlink` - Generate secure link for replied media
- `/batch` - Start batch upload
- `/custombatch TITLE` - Start batch with custom title
- `/broadcast` - Broadcast to all users
- `/settings` - Settings panel
- `/fsub add CHANNEL USERNAME` - Add force-sub channel
- `/fsub remove CHANNEL_ID` - Remove force-sub
- `/fsub list` - List channels

### Utility Commands
- `/cancelbatch` - Cancel ongoing batch
- `/cancelbroadcast` - Cancel broadcast

## 🔒 Security Features

### Anti-Download Protection
```python
# Files sent with protect_content=True
# Users can view/stream but cannot download
# Works for videos, photos, documents
```

### Token System
- JWT tokens with expiration
- Encrypted file access tokens
- HMAC-signed batch tokens
- Automatic expiry after 24h

### Access Control
- Premium check middleware
- Force-sub verification
- Admin permission system
- Ban system

## 🎨 Customization

### Bot Appearance
Edit `config/settings.py`:
- `BOT_NAME` - Bot display name
- `WELCOME_IMAGES` - List of welcome image URLs
- `WELCOME_CAPTION` - Welcome text

### Button Colors
Edit `utils/helpers.py`:
- UI.COLORS - color emoji mapping
- Available: red, blue, green, yellow, purple, orange

### Premium Pricing
Edit `handlers/admin.py` → `_handle_premium()`:
- Update pricing list
- Add currency/duration options

### File Size Limit
Edit `config/settings.py`:
- `MAX_FILE_SIZE` (default 2GB)

## 📊 Statistics

Bot tracks:
- Total users
- Premium users count
- Files shared
- Links generated
- Batches created
- Broadcasts sent
- Uptime

Access via `/settings` → "Detailed Stats"

## 🐛 Troubleshooting

### Bot not starting
- Check environment variables
- Verify API_ID/HASH are numbers
- Test MongoDB connection
- Check logs in `bot.log`

### Media not downloading
- Use `/genlink` for replied media first
- Check if you have premium access
- Verify token expiration

### Force-sub not working
- Bot must be admin in channel
- Channel must be public or have username
- Use channel ID or @username

### Files not showing in batch
- Batch is limited to 100 files
- Only media files counted
- Use `/cancelbatch` to reset session

## 📈 Scaling

### For High Traffic
1. Enable Redis in `REDIS_URL` for faster rate limiting
2. Use MongoDB Atlas for database
3. Increase bot workers in `bot/client.py`
4. Consider sharding by adding multiple user clients

### Performance Tips
- Use `aiohttp` session pool
- Cache frequent queries (Redis)
- Optimize MongoDB indexes
- Deploy on Railway/Render for auto-scaling

## 🤝 Support

- **Owner:** @A_Gatherers_isekai_In_Hindi
- **Issues:** Create GitHub issue
- **Contributions:** PRs welcome!

## 📄 License

MIT License - Feel free to use and modify

## 🙏 Credits

- Pyrogram team for amazing framework
- Motor for async MongoDB driver
- All contributors

---

**Made with ❤️ for the anime community**