import asyncio
from pyrogram import Client
from config.settings import Config

async def test():
    print(f'Testing token: {Config.BOT_TOKEN[:20]}...')
    try:
        app = Client('fresh_test', api_id=Config.API_ID, api_hash=Config.API_HASH, bot_token=Config.BOT_TOKEN)
        await app.start()
        me = await app.get_me()
        print(f'SUCCESS! Bot: @{me.username} (ID: {me.id})')
        await app.stop()
        # Clean up
        import os
        if os.path.exists('fresh_test.session'):
            os.remove('fresh_test.session')
        print('Session file removed.')
    except Exception as e:
        print(f'ERROR: {e}')
        import traceback
        traceback.print_exc()

asyncio.run(test())