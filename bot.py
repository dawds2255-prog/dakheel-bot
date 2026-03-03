import telebot
import google.generativeai as genai
import os

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

bot = telebot.TeleBot(TELEGRAM_TOKEN)

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

chat_histories = {}

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    bot_username = bot.get_me().username
    is_called = False

    if message.entities:
        for entity in message.entities:
            if entity.type == "mention":
                mention = message.text[entity.offset:entity.offset+entity.length]
                if mention.replace("@","") == bot_username:
                    is_called = True

    if message.reply_to_message and message.reply_to_message.from_user.username == bot_username:
        is_called = True

    if not is_called:
        return

    chat_id = message.chat.id

    if chat_id not in chat_histories:
        chat_histories[chat_id] = []

    chat_histories[chat_id].append({
        "role": "user",
        "parts": [message.text]
    })

    chat_histories[chat_id] = chat_histories[chat_id][-10:]

    response = model.generate_content(chat_histories[chat_id])

    bot.reply_to(message, response.text)

    chat_histories[chat_id].append({
        "role": "model",
        "parts": [response.text]
    })

bot.infinity_polling()
