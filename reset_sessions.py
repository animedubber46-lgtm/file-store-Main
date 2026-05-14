# Clean reset script
import os

# Delete all session files
session_files = [
    'bot_session.session',
    'bot_session.session-journal',
    'user_session.session',
    'user_session.session-journal',
    'test_session.session'
]

print("Cleaning session files...")
for f in session_files:
    if os.path.exists(f):
        os.remove(f)
        print(f"  Deleted: {f}")
    else:
        print(f"  Not found: {f}")

print("\nSession files cleaned!")
print("Now get a FRESH bot token from @BotFather:")
print("  1. @BotFather → /mybots")
print("  2. Select your bot")
print("  3. /revoke (to invalidate old token)")
print("  4. /newbot (create new)")
print("  5. Copy the NEW token")
print("  6. Update .env with new token")
print("  7. Run: python main.py")