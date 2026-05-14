# Bot Configuration

## Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file in the root directory:

```bash
# Required - Get from https://my.telegram.org
API_ID=12345678
API_HASH=your_api_hash_here

# Required - Get from @BotFather
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

# Required - Your Telegram user ID (from @userinfobot)
OWNER_ID=123456789

# Required - MongoDB connection string
# Get free at https://cloud.mongodb.com
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/database_name

# Required - Private channel for logs (bot must be admin)
LOG_CHANNEL=-1001234567890
```

### 3. Generate a Secret Key
Generate a secure 32+ character secret key:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```
Add to `.env`:
```bash
SECRET_KEY=your-generated-secret-key-here
```

### 4. Run the Bot
```bash
python main.py
```

## Bot Commands

### User Commands
- `/start` - Start bot with welcome message
- `/help` - Show help

### Owner Commands
- `/premium USER_ID [DAYS]` - Give/remove premium
  - `/premium 123456 30` → 30 days premium
  - `/premium 123456 -Remove` → remove premium
- `/addadmin USER_ID` - Add admin
- `/fsub add CHANNEL_ID USERNAME` - Add force-sub channel
- `/fsub remove CHANNEL_ID` - Remove force-sub
- `/fsub list` - List all channels
- `/rsub` - Alias for `/fsub remove`

### Admin Commands
- `/genlink` - Generate secure link (reply to media)
- `/batch` - Start batch upload
- `/custombatch TITLE` - Batch with custom title
- `/cancelbatch` - Cancel current batch
- `/broadcast` - Broadcast to all users
- `/cancelbroadcast` - Cancel broadcast
- `/settings` - Bot settings panel

## How It Works

### File Upload Flow
1. Admin sends video/photo/document to bot
2. Reply with `/genlink`
3. Bot generates encrypted token + access link
4. Link format: `https://t.me/YourBot?start=TOKEN_HERE`
5. Only premium users can access the file

### Batch Creation Flow
1. Send `/batch` or `/custombatch Title`
2. Send all media files (up to 100)
3. Click "Done" button
4. Bot creates batch link: `https://t.me/YourBot?start=batch_BATCHID`
5. Premium users can access all files

### Force Subscription
- Users must join required channels before using bot
- Admin adds channels with `/fsub add`
- Refresh button allows re-check
- Premium users can skip force-sub

### Premium System
- Owner grants premium via `/premium USER_ID DAYS`
- Premium users get:
  - Unlimited file access
  - Stream/download protected content
  - Batch sharing
  - No download restrictions

## Deployment

### Railway
1. Push to GitHub
2. Create new Railway project
3. Connect GitHub repo
4. Add environment variables
5. Deploy

### Docker
```bash
docker build -t premium-bot .
docker run -d -e API_ID=... -e API_HASH=... -e BOT_TOKEN=... -e OWNER_ID=... -e MONGO_URI=... -e LOG_CHANNEL=... premium-bot
```

### VPS/Render
```bash
git clone <repo>
cd premium-bot
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your values
python main.py
```

## Database Collections (MongoDB)

- `users` - All bot users
- `premium_users` - Premium access records
- `admins` - Admin list
- `files` - Uploaded file metadata
- `batches` - Batch collections
- `force_sub_channels` - FSub configuration
- `settings` - Bot settings
- `stats` - Bot statistics
- `logs` - Action logs

## Security Notes

- All tokens are encrypted with Fernet (AES)
- Tokens expire after 24 hours
- Files are sent with `protect_content=True`
- Original file IDs are hidden from users
- Premium check enforced on every file access
- Force-sub verification on protected routes

## Troubleshooting

**Bot won't start:**
- Check all env variables are set
- Verify MongoDB URI is correct
- Ensure bot token is valid

**Media not downloading:**
- User must have premium
- Token must be valid (not expired)
- File must exist in database

**Force-sub not working:**
- Bot must be admin in channel
- Channel must have public username
- Use channel ID or @username

## Support
Owner: @A_Gatherers_isekai_In_Hindi