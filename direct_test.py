import asyncio
from pyrogram import Client
from config.settings import Config

async def test():
    token = Config.BOT_TOKEN
    print(f'Token from Config: {token[:30]}...')
    print(f'Length: {len(token)}')

    try:
        app = Client('direct_test', api_id=Config.API_ID, api_hash=Config.API_HASH, bot_token=token)
        await app.start()
        me = await app.get_me()
        print(f'[SUCCESS] Bot started: @{me.username} (ID: {me.id})')
        await app.stop()
        import os
        if os.path.exists('direct_test.session'):
            os.remove('direct_test.session')
    except Exception as e:
        print(f'[ERROR] {type(e).__name__}: {e}')

asyncio.run(test())