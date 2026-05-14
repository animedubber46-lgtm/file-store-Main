import os
from dotenv import load_dotenv

# Force reload with override
load_dotenv(override=True)

token = os.getenv('BOT_TOKEN', 'NOT FOUND')
print(f'BOT_TOKEN after reload: {token[:30]}...')
print(f'Matches .env? Expected: 8276303990:AAFOx2B-tSJIZtNNRL8w2_hU5R8TKR-yLXQ')