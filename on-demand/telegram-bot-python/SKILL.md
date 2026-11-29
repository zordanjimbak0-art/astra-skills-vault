---
name: telegram-bot-python
description: Telegram bot with python-telegram-bot v20+, ConversationHandler FSM, webhooks
tags: [telegram, bot, python, python-telegram-bot, fsm, webhook, async]
tier: on-demand
version: 1.0.0
---

# Telegram Bot — python-telegram-bot v20+

## Install
```bash
pip install python-telegram-bot[job-queue] python-dotenv
```

## Minimal Bot
```python
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f'Hello {update.effective_user.first_name}!')

async def echo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(update.message.text)

def main():
    app = Application.builder().token('TOKEN').build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    app.run_polling()

if __name__ == '__main__': main()
```

## ConversationHandler (FSM)
```python
from telegram.ext import ConversationHandler, CommandHandler, MessageHandler, filters

NAME, AGE, CONFIRM = range(3)

async def ask_name(u, c): await u.message.reply_text('Your name?'); return NAME
async def got_name(u, c):
    c.user_data['name'] = u.message.text
    await u.message.reply_text('Your age?'); return AGE
async def got_age(u, c):
    c.user_data['age'] = u.message.text
    await u.message.reply_text(f"Name:{c.user_data['name']} Age:{c.user_data['age']} OK? (yes/no)")
    return CONFIRM
async def confirm(u, c):
    if u.message.text.lower() == 'yes': await u.message.reply_text('Saved!')
    else: await u.message.reply_text('Cancelled.')
    return ConversationHandler.END

conv = ConversationHandler(
    entry_points=[CommandHandler('register', ask_name)],
    states={NAME:[MessageHandler(filters.TEXT & ~filters.COMMAND, got_name)],
            AGE:[MessageHandler(filters.TEXT & ~filters.COMMAND, got_age)],
            CONFIRM:[MessageHandler(filters.TEXT & ~filters.COMMAND, confirm)]},
    fallbacks=[CommandHandler('cancel', lambda u,c: ConversationHandler.END)],
)
```

## Inline Keyboard
```python
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

async def menu(update, ctx):
    kb = [[InlineKeyboardButton('A', callback_data='a'), InlineKeyboardButton('B', callback_data='b')]]
    await update.message.reply_text('Choose:', reply_markup=InlineKeyboardMarkup(kb))

async def button(update, ctx):
    q = update.callback_query; await q.answer()
    await q.edit_message_text(f'Chose: {q.data}')
```

## Tips
- ctx.user_data for per-user state, ctx.chat_data for per-chat
- Schedule jobs: ctx.job_queue.run_repeating(callback, interval=60)
- Webhook: app.updater.start_webhook(listen='0.0.0.0', port=8443, url_path='TOKEN')