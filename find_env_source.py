import os
from dotenv import dotenv_values

# Check all possible .env locations
locations = [
    os.path.join(os.getcwd(), '.env'),
    os.path.expanduser('~/.env'),
    os.path.expanduser('~/.bot.env'),
    '/etc/.env',
]

print('Checking .env locations:')
for loc in locations:
    exists = os.path.exists(loc)
    print(f'  {loc}: {"EXISTS" if exists else "not found"}')
    if exists:
        with open(loc, 'r') as f:
            for line in f:
                if 'BOT_TOKEN' in line and not line.strip().startswith('#'):
                    print(f'    -> {line.strip()}')

# Also check what dotenv actually loaded
print('\nWhat dotenv loaded:')
loaded = dotenv_values('.env')
print(f'BOT_TOKEN from dotenv: {loaded.get("BOT_TOKEN", "NOT FOUND")[:40]}...')

# Check environment variables directly
print(f'\nOS environ BOT_TOKEN: {os.environ.get("BOT_TOKEN", "NOT SET")[:40] if os.environ.get("BOT_TOKEN") else "NOT SET"}')