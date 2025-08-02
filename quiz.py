from telethon import TelegramClient, events
from telethon.tl.types import MessageMediaPoll, ReplyInlineMarkup
import logging
import sys
import os

# --- YOUR CREDENTIALS & SESSION ---
api_id = 14505668
api_hash = '261ac36c87abce0e7f47504070b14dc2'
session_name = 'quiz_logic_bot'

# --- SOURCE & TARGET CONFIG ---
SOURCE_GROUP_USERNAME = 'FUNToken_OfficialChat'
TARGET_CHANNEL_ID     = -1002730596164

# --- QUIZ IDENTIFIERS ---
QUIZ_IDENTIFIERS = [
    '🧠 quick quiz! – answer within',
    '🧩 emoji puzzle! – answer within',
    'reward: 1 wheel of fortune',
    'choose the correct option below'
]

# --- LOGGING SETUP ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler('quiz_detection.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

# --- INITIALIZE TELETHON CLIENT ---
client = TelegramClient(session_name, api_id, api_hash)

async def extract_and_send_quiz(event, source):
    msg = event.message
    question = msg.raw_text.strip()
    options = []

    # Extract inline-button options
    if msg.reply_markup and isinstance(msg.reply_markup, ReplyInlineMarkup):
        for row in msg.reply_markup.rows:
            for btn in row.buttons:
                if hasattr(btn, 'text') and btn.text.strip():
                    options.append(btn.text.strip())
    # Extract poll options
    elif isinstance(msg.media, MessageMediaPoll) and msg.media.poll.quiz:
        for opt in msg.media.poll.options:
            options.append(opt.text)

    # Clean duplicate emoji prefixes
    emoji_prefixes = ['🅐','🅑','🅒','🅓','🅔','🅕','🅖','🅗']
    clean_opts = []
    for opt in options:
        opt_text = opt.strip()
        while any(opt_text.startswith(p) for p in emoji_prefixes):
            opt_text = opt_text[1:].lstrip()
        if opt_text:
            clean_opts.append(opt_text)

    # Skip if not enough options
    if len(clean_opts) < 2:
        logging.warning(f"Quiz ID={msg.id} skipped: only {len(clean_opts)} option(s)")
        return

    # Format options
    formatted = '\n'.join(f"{emoji_prefixes[i]}  {opt}" for i, opt in enumerate(clean_opts))

    # Compose and send quiz message (AI section removed)
    quiz_msg = (
        "🧩 QUIZ AGYAAAAA 🏃🏻🏃🏼‍♀️\n\n"
        "📝 Question:\n" f"{question}\n\n"
        "📋 Options:\n" f"{formatted}\n\n"
        f"🔗 [View Original](https://t.me/{SOURCE_GROUP_USERNAME}/{msg.id})\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n"
        "🕊️ AFFIYA COMMUNITY 🕊️\n"
        "🤖 AFIYA ROBOT 🤖"
    )
    await client.send_message(TARGET_CHANNEL_ID, quiz_msg, link_preview=True)
    logging.info(f"Quiz ID={msg.id} reposted [source={source}]")

# Event handler
@client.on(events.NewMessage(chats=SOURCE_GROUP_USERNAME))
async def handler(event):
    msg = event.message
    text = (msg.raw_text or '').lower()
    has_buttons = bool(msg.reply_markup)
    has_poll = isinstance(msg.media, MessageMediaPoll)

    # Poll quizzes
    if has_poll and msg.media.poll.quiz:
        await extract_and_send_quiz(event, 'poll')
        return

    # Button quizzes
    if has_buttons:
        matches = [kw for kw in QUIZ_IDENTIFIERS if kw in text]
        if len(matches) >= 2:
            await extract_and_send_quiz(event, 'buttons')
            return

    # Text-only quizzes
    if all(kw in text for kw in QUIZ_IDENTIFIERS):
        await extract_and_send_quiz(event, 'text')

# Main runner
async def main():
    await client.connect()
    if not await client.is_user_authorized():
        phone = os.getenv('TG_PHONE') or input('Enter phone (+countrycode): ')
        await client.send_code_request(phone)
        await client.sign_in(phone, input('Code: '))
    print('🤖 Bot started — logic-only mode')
    await client.run_until_disconnected()

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())
