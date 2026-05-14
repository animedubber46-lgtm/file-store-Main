# Read .env directly without dotenv
with open(r'E:\bot\file store\.env', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print('Contents of .env:')
for i, line in enumerate(lines, 1):
    if line.strip() and not line.strip().startswith('#'):
        print(f'{i}: {line.rstrip()}')

# Extract BOT_TOKEN
for line in lines:
    if line.startswith('BOT_TOKEN='):
        token = line.split('=', 1)[1].strip()
        print(f'\nBOT_TOKEN value: {repr(token)}')
        print(f'Length: {len(token)}')
        print(f'First 30 chars: {token[:30]}')
        break