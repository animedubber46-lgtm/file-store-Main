# 🚀 DEPLOYMENT CHECKLIST

## Before You Start
- [ ] You have Python 3.11+ installed
- [ ] You have a Telegram account
- [ ] You have MongoDB account (free at mongodb.com)

---

## Step 1: Get Telegram API Credentials

1. Go to https://my.telegram.org
2. Login with your phone number
3. Go to **API Development Tools**
4. Create a new application:
   - App title: `Premium File Bot`
   - Short name: `filebot`
   - Platform: `Web`
   - Description: `Secure file sharing bot`
5. Click **Create Application**
6. Copy:
   - `api_id` → **API_ID**
   - `api_hash` → **API_HASH**

---

## Step 2: Create Bot & Get Token

1. Open Telegram, search **@BotFather**
2. `/newbot` → Choose name → Choose username
3. Copy the token (format: `123456:ABC-defGHIjkl...`)
4. Save as **BOT_TOKEN**

---

## Step 3: Get Your User ID

1. Search **@userinfobot** in Telegram
2. Send `/start`
3. Copy the `id` number
4. Save as **OWNER_ID**

---

## Step 4: Setup MongoDB

1. Go to https://cloud.mongodb.com
2. Create free account / login
3. Click **Build a Database** → Choose M0 (free)
4. Choose cloud provider & region
5. Create cluster
6. Click **Database Access** → Add New Database User
   - Username: `botuser` (or any)
   - Password: generate strong password
   - Save credentials
7. Click **Network Access** → Add IP Address → `0.0.0.0/0` (allow all)
8. Go back to **Collections** → Click **Connect** → **Connect your application**
9. Copy connection string:
   ```
   mongodb+srv://botuser:password@cluster.mongodb.net
   ```
10. Replace `password` with your actual password
11. Append database name: `/premium_bot`
12. Final format:
    ```
    mongodb+srv://botuser:password@cluster.mongodb.net/premium_bot
    ```
13. Save as **MONGO_URI**

---

## Step 5: Create Log Channel

1. Create a new **private channel** in Telegram
2. Name it: `Bot Logs`
3. Add your bot as **administrator**:
   - Go to channel → Edit → Administrators → Add admin
   - Search your bot by username
   - Give **Post Messages** permission
4. Get channel ID:
   - Forward any message from channel to **@getidsbot**
   - Or use: `@RawDataBot` to get full chat info
   - Channel ID format: `-1001234567890`
5. Save as **LOG_CHANNEL**

---

## Step 6: Generate Secret Key

Open terminal and run:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output (64-character hex string) as **SECRET_KEY**

---

## Step 7: Configure Environment

1. In project folder, create `.env` file:
   ```bash
   copy .env.example .env
   ```
2. Edit `.env` with your values:

   ```env
   # Telegram API
   API_ID=12345678
   API_HASH=your_api_hash_here
   BOT_TOKEN=your_bot_token_here

   # Owner
   OWNER_ID=123456789

   # Database
   MONGO_URI=mongodb+srv://botuser:password@cluster.mongodb.net/premium_bot

   # Logging
   LOG_CHANNEL=-1001234567890

   # Security
   SECRET_KEY=64characters_long_hex_string_here

   # Optional
   BOT_USERNAME=YourBotUsername
   BOT_NAME=Premium File Share Bot
   ```

3. Save the file

---

## Step 8: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** If pip fails, upgrade first:
```bash
python -m pip install --upgrade pip
```

---

## Step 9: Test Locally

```bash
python main.py
```

**Expected output:**
```
2026-05-14 13:52:xx - __main__ - INFO ==================================================
2026-05-14 13:52:xx - __main__ - INFO 🚀 Starting Premium File Share Bot
2026-05-14 13:52:xx - __main__ - INFO ==================================================
2026-05-14 13:52:xx - bot.client - INFO Starting bot...
2026-05-14 13:52:xx - bot.client - INFO Bot @YourBotUsername is now running!
```

If you see errors:
1. Check `.env` values are correct
2. Verify MongoDB connection string
3. Ensure bot token is valid
4. Make sure all dependencies installed

---

## Step 10: Deploy to Railway (Easiest)

### Option A: GitHub + Railway
1. Create new GitHub repo
2. Push code:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/username/repo.git
   git push -u origin main
   ```
3. Go to https://railway.app
4. New Project → Deploy from GitHub repo
5. Add **Environment Variables**:
   - `API_ID`
   - `API_HASH`
   - `BOT_TOKEN`
   - `OWNER_ID`
   - `MONGO_URI`
   - `LOG_CHANNEL`
   - `SECRET_KEY`
6. Click **Deploy**
7. Wait for logs to show "Bot is running"

### Option B: Direct Railway CLI
```bash
npm install -g @railway/cli
railway login
railway init
railway add
# Set variables in dashboard or via CLI
railway up
```

---

## Step 11: Deploy with Docker

```bash
# Build image
docker build -t premium-file-bot .

# Run container
docker run -d \
  --name filebot \
  --restart unless-stopped \
  -e API_ID=12345 \
  -e API_HASH=your_hash \
  -e BOT_TOKEN=your_token \
  -e OWNER_ID=123456 \
  -e MONGO_URI=your_mongo_uri \
  -e LOG_CHANNEL=-1001234567890 \
  -e SECRET_KEY=your_secret_key \
  premium-file-bot

# View logs
docker logs -f filebot
```

---

## Step 12: Deploy on VPS (Ubuntu)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python + pip
sudo apt install python3 python3-pip git -y

# Clone repo
git clone https://github.com/username/repo.git
cd repo

# Create virtualenv
python3 -m venv venv
source venv/bin/activate

# Install deps
pip install -r requirements.txt

# Setup .env
cp .env.example .env
nano .env   # or use any editor

# Run bot (use screen or tmux)
screen -S filebot
python main.py
# Press Ctrl+A then D to detach

# To re-attach:
screen -r filebot
```

**Or use systemd service:**

Create `/etc/systemd/system/filebot.service`:
```ini
[Unit]
Description=Premium File Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/filebot
Environment="PATH=/opt/filebot/venv/bin"
ExecStart=/opt/filebot/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable filebot
sudo systemctl start filebot
sudo systemctl status filebot
```

---

## Step 13: Bot Setup (First Run)

Once bot is online:

1. **Start bot in Telegram:**
   ```
   /start
   ```
   Bot should send welcome image + keyboard

2. **Set owner as admin (already done):**
   - Owner has implicit admin rights

3. **Add force-sub channels** (optional):
   ```
   /fsub add -1001234567890 mychannel
   ```
   First add bot to channel as admin!

4. **Give yourself premium** (to test):
   ```
   /premium YOUR_USER_ID 30
   ```

5. **Test file upload:**
   - Send a video to bot (as admin)
   - Reply `/genlink`
   - Copy link
   - Open link in another account (premium required)

---

## Step 14: Verify Everything Works

### Test User Flow (non-premium)
1. `/start` → Welcome message ✓
2. `/genlink` → Should show "Premium required" ✓
3. `/batch` → Should show "Premium required" ✓

### Test Admin Flow
1. Send video → Bot confirms upload ✓
2. `/genlink` → Generates token link ✓
3. Click link → Opens in bot ✓
4. Should be able to view file ✓

### Test Premium Flow
1. Give user premium: `/premium USER_ID 30` ✓
2. Login as that user ✓
3. `/genlink` → Should work ✓
4. Click link → Bot sends protected file ✓
5. Try to forward file → Should be blocked ✓

---

## Step 15: Monitoring & Logs

### Check Bot Logs
```bash
# Local
tail -f bot.log

# Docker
docker logs -f filebot

# Railway
railway logs

# Systemd
sudo journalctl -u filebot -f
```

### Check MongoDB Data
```bash
# Connect to MongoDB Compass or use mongosh
mongosh "mongodb+srv://cluster.mongodb.net/premium_bot"
> show collections
> db.users.find().limit(5).pretty()
> db.premium_users.find().pretty()
```

### Bot Statistics
Use `/settings` in bot to see:
- Total users
- Premium count
- Files shared
- Batches created
- Uptime

---

## Step 16: Maintenance

### Update Bot
```bash
git pull
pip install -r requirements.txt --upgrade
# Restart bot
```

### Backup Database
```bash
# MongoDB Atlas has automatic backups (free tier)
# For manual backup:
mongodump --uri="mongodb+srv://..." --out=backup/
```

### Monitor Health
```bash
# Check if bot is running
ps aux | grep python

# Check memory usage
free -h

# View recent errors
grep "ERROR" bot.log | tail -20
```

---

## Step 17: Scaling (High Traffic)

If bot has 1000+ users:

1. **Upgrade MongoDB** to M10+ (more RAM, CPU)
2. **Enable Redis** for rate limiting:
   - Add `REDIS_URL` to .env
   - Install `redis` package (already in requirements)
3. **Increase bot workers** in `bot/client.py`:
   ```python
   self.bot = Client(..., workers=8)  # Default 4
   ```
4. **Deploy multiple instances** (sharding):
   - Use different `BOT_TOKEN`s
   - Different MongoDB collections or databases
   - Load balancer (not needed for most use cases)

---

## Troubleshooting

### Bot crashes on startup
- Check `.env` values are correct
- Verify MongoDB URI connection
- Ensure `API_ID` is integer (no quotes)
- Run `python -c "from config.settings import Config; Config().validate()"`

### Bot not responding
- Check internet connection
- Verify bot token is correct
- Look for errors in logs: `tail -f bot.log`
- Restart bot

### Files not being protected
- Make sure `protect_content=True` in send calls
- Check `handlers/callbacks.py` line ~350
- Verify file token generation

### Force-sub not working
- Bot must be admin in channel
- Channel must have username (public) or use ID
- Use `-100` prefix for channel IDs
- Check `force_sub_channels` collection in DB

### Broadcast fails
- Bot may be rate-limited by Telegram
- Add `await asyncio.sleep(0.05)` between sends (already there)
- Check for FloodWait errors in logs
- Wait and retry after 5 minutes

---

## Support

If you encounter issues:
1. Check logs in `bot.log`
2. Verify all environment variables
3. Test MongoDB connection separately
4. Open GitHub issue with:
   - Error logs
   - Python version
   - OS details
   - Steps to reproduce

---

**Bot is now ready to use! 🎉**