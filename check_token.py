import re

with open('.env', 'r', encoding='utf-8') as f:
    content = f.read()

# Find BOT_TOKEN line
match = re.search(r'BOT_TOKEN=(.+)', content)
if match:
    token = match.group(1).strip()
    print(f'Token: {token[:30]}...')
    print(f'Length: {len(token)}')
    print(f'Raw repr: {repr(token[:30])}')
    print(f'Colon count: {token.count(":")}')

    parts = token.split(':')
    if len(parts) == 2:
        print(f'Bot ID: {parts[0]}')
        print(f'Hash part length: {len(parts[1])}')
        print(f'Hash part: {parts[1][:20]}...')