import os
from dotenv import load_dotenv
import dotenv

# Find all .env files
print('Searching for .env files...')
for root, dirs, files in os.walk('.'):
    for file in files:
        if file == '.env' or file.endswith('.env'):
            path = os.path.join(root, file)
            print(f'Found: {path}')
            with open(path, 'r') as f:
                content = f.read()
            # Show BOT_TOKEN line
            for line in content.split('\n'):
                if 'BOT_TOKEN' in line and not line.strip().startswith('#'):
                    print(f'  BOT_TOKEN: {line}')

print()

# Check what dotenv is actually loading
print('Current working directory:', os.getcwd())
print('Loading .env with dotenv...')
load_dotenv()
token = os.getenv('BOT_TOKEN', 'NOT FOUND')
print(f'Token loaded: {repr(token[:40])}...')
print(f'Token length: {len(token)}')