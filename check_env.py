import os
from dotenv import load_dotenv

load_dotenv()

token = os.getenv('BOT_TOKEN', '')
print(f'Token from .env: {repr(token)}')
print(f'Length: {len(token)}')
print(f'Has newline: {chr(10) in token}')
print(f'Has carriage return: {chr(13) in token}')
print(f'Has spaces at ends: "{token.strip()}" != "{token}"')

# Show hex representation of first 50 chars
print(f'Hex (first 50): {token[:50].encode().hex()}')