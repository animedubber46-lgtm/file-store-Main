# 🚀 Premium Telegram Anime File Share Bot

**Production-ready** advanced file sharing bot with premium access control, anti-download protection, force subscription, batch sharing, and broadcast capabilities.

---

## 📦 What's Included

### Complete Python Project
- `main.py` - Entry point with graceful shutdown
- `bot/client.py` - Pyrogram bot + MTProto user client manager
- `config/settings.py` - Environment-based configuration
- `database/db.py` - Full MongoDB async operations (Motor)
- `handlers/` - Modular command handlers
- `utils/` - Security, middleware, UI helpers, logging

### Security Features
- **Fernet encryption** for all access tokens
- **JWT-style** payload with expiration
- **Anti-download** via `protect_content=True`
- **Hidden file IDs** - original sources never exposed
- **Token expiry** - automatic cleanup after 24h

### Premium System
- `/premium USER_ID [DAYS]` - Owner-controlled
- Premium middleware on protected routes
- Custom messaging for non-premium users
- Auto-expiry tracking in database

### Force-Subscription
- Multi-channel support
- Real-time join verification
- Refresh button for re-check
- Admin panel to manage channels

### Batch Sharing
- `/batch` - Quick batch creation
- `/custombatch TITLE` - Custom named batches
- Up to 100 files per batch
- Pagination-ready architecture

### Broadcasting
- Full Unicode support (text + media)
- Stats tracking (sent/failed/blocked)
- Cancel broadcast mid-way
- Admin permission required

---

## 📁 File Structure

```
premium-file-bot/
├── bot/
│   └── client.py               # BotManager with Pyrogram clients
├── config/
│   └── settings.py             # Config from .env (API_ID, MONGO_URI, etc.)
├── database/
│   └── db.py                   # MongoDB collections + queries
├── handlers/
│   ├── start.py                # /start, /help
│   ├── admin.py                # /premium, /addadmin
│   ├── links.py                # /genlink
│   ├── batch.py                # /batch, /custombatch, batch callbacks
│   ├── broadcast.py            # /broadcast, /cancelbroadcast
│   ├── settings.py             # /settings panel
│   ├── fsub.py                 # /fsub, /rsub
│   ├── media.py                # Upload handler + batch integration
│   ├── callbacks.py            # All button callback logic
│   └── help.py                 # /help text
├── utils/
│   ├── helpers.py              # UI builder, BotMessages, Formatter
│   ├── security.py             # File size, sanitization
│   ├── tokens.py               # TokenManager with Fernet encryption
│   ├── middleware.py           # @require_premium, @require_admin
│   └── logger.py               # Telegram log channel integration
├── main.py                     # Async entry point
├── requirements.txt            # Python dependencies
├── Procfile                    # Railway deployment
├── Dockerfile                  # Container build
├── .env.example                # Env template
├── sample.env                  # Alternative template
├── SETUP.md                    # Setup instructions
└── README.md                   # Full documentation
```

---

## 🔧 Quick Setup

1. **Install Python 3.11+**
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Create `.env` file:**
   ```env
   API_ID=12345
   API_HASH=your_api_hash
   BOT_TOKEN=your_bot_token
   OWNER_ID=123456789
   MONGO_URI=mongodb+srv://...
   LOG_CHANNEL=-1001234567890
   SECRET_KEY=your-32-char-secret-key
   ```
4. **Run the bot:**
   ```bash
   python main.py
   ```

---

## 🎯 Key Features

### 1. Secure File Streaming
- Files protected with `protect_content=True`
- No direct forwarding/download from Telegram
- Streaming enabled for videos
- Temporary token-based access

### 2. Premium Verification Middleware
```python
@require_premium
async def genlink_command(...):
    # Only premium users reach here
    pass
```

### 3. Force Subscription
```python
@require_subscription
async def start_command(...):
    # Checks all required channels
    # Shows refresh button
```

### 4. Token Management
```python
token = token_manager.generate_access_token(user_id, file_id)
valid, payload = token_manager.verify_token(token)
```

### 5. Batch System
- Global `batch_sessions` dict tracks per-user batch state
- Auto-cleanup after creation
- Supports 100 files per batch
- Custom titles via `/custombatch Title`

---

## 📊 Database Schema

### Collections
- **users** - `user_id`, `username`, `first_name`, `joined_at`, `is_banned`
- **premium_users** - `user_id`, `is_premium`, `expires_at`, `added_by`
- **admins** - `user_id`, `permissions[]`, `added_by`, `is_active`
- **files** - `file_id`, `user_id`, `access_token`, `is_premium_only`, `downloads`
- **batches** - `batch_id`, `user_id`, `title`, `files[]`, `created_at`
- **force_sub_channels** - `channel_id`, `channel_username`, `title`, `is_required`
- **settings** - `key`, `value`
- **stats** - `type`, `value`
- **logs** - `action`, `details`, `timestamp`

---

## 🎨 UI Design

### Button Colors
- 🔵 Blue - Help, Join Channel, Settings
- 🔴 Red - Refresh, Cancel, Delete
- 🟢 Green - Premium, Done, Confirm
- 🟡 Yellow - Add Admin, Admin Panel
- ⚪ White - General info/back

### Welcome Images
Random selection from 6 pre-defined anime wallpapers:
```python
WELCOME_IMAGES = [
    "https://t4.ftcdn.net/jpg/18/54/74/05/...",
    "https://img.freepik.com/...",
    # ... 6 total
]
```

---

## 🚀 Deployment Guide

### Railway
1. Push to GitHub
2. Create Railway project → Connect repo
3. Add environment variables
4. Deploy (auto-detects `Procfile`)

### Docker
```dockerfile
docker build -t premium-bot .
docker run -d --name bot \
  -e API_ID=... -e API_HASH=... \
  -e BOT_TOKEN=... -e MONGO_URI=... \
  premium-bot
```

### VPS / Render
```bash
git clone <repo>
cd premium-bot
pip install -r requirements.txt
cp .env.example .env
# Edit .env
python main.py
# Use screen/tmux or systemd for persistence
```

---

## 📝 Command Reference

| Command | Access | Description |
|---------|--------|-------------|
| `/start` | All | Show welcome + keyboard |
| `/help` | All | Show help text |
| `/genlink` | Admin | Generate secure link for replied media |
| `/batch` | Admin | Start batch upload |
| `/custombatch Title` | Admin | Batch with custom title |
| `/cancelbatch` | Admin | Cancel ongoing batch |
| `/broadcast` | Admin | Send message to all users |
| `/cancelbroadcast` | Admin | Cancel broadcast |
| `/settings` | Admin | Bot settings + stats |
| `/premium USER_ID [DAYS]` | Owner | Give/remove premium |
| `/addadmin USER_ID` | Owner | Add admin |
| `/fsub add CHANNEL USERNAME` | Owner | Add force-sub channel |
| `/fsub remove CHANNEL_ID` | Owner | Remove force-sub |
| `/fsub list` | Owner | List all channels |

---

## 🔐 Security Architecture

### Token Flow
1. User sends media → Bot stores with `file_id`
2. `/genlink` → `TokenManager.generate_access_token(user_id, file_id)`
3. Token encrypted with Fernet (AES-128)
4. Link: `https://t.me/Bot?start=ENCRYPTED_TOKEN`
5. User clicks → Bot decrypts → Verifies user + file → Sends protected media

### Protection Layers
- **Transport**: HTTPS (Telegram)
- **Token**: Fernet symmetric encryption
- **Expiry**: 24-hour TTL
- **Content**: `protect_content=True` flag
- **Access**: Premium check + token validation

---

## 📈 Statistics Tracked

- Total users
- Premium users count
- Files shared
- Links generated
- Batches created
- Broadcasts sent
- Bot uptime
- Downloads per file

Access via `/settings` → "Detailed Stats"

---

## 🛠️ Dependencies

**Core:**
- `pyrogram==2.0.106` - Telegram MTProto/Bot API
- `motor==3.3.2` - Async MongoDB driver
- `tgcrypto==1.2.5` - Crypto acceleration

**Utilities:**
- `python-dotenv` - Env file loader
- `aiofiles` - Async file ops
- `cryptography` - Fernet encryption
- `PyJWT` - Token handling (if JWT needed)
- `pillow` - Image processing (optional)
- `redis` - Caching (optional)

---

## 📞 Support

**Owner:** @A_Gatherers_isekai_In_Hindi  
**Issues:** GitHub Issues  
**License:** MIT

---

## ✨ Features Summary

✅ Secure premium streaming  
✅ Force-subscription with multiple channels  
✅ Batch sharing (custom titles)  
✅ Broadcast with stats  
✅ Admin tier system (owner + admins)  
✅ Premium access control  
✅ Token-based encrypted links  
✅ Anti-download/anti-forward protection  
✅ Attractive inline UI (red/blue/green)  
✅ MongoDB storage  
✅ Async optimized  
✅ Cross-platform (Windows/Linux)  
✅ Docker + Railway ready  

---

**Made with ❤️ for the anime community**