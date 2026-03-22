import telebot
import requests

TOKEN = '8530591635:AAEkdHkOd9qMxBPddr_NSSXlNKplAoWN4Gg'
API_URL = 'http://localhost:5000/tasks' 

bot = telebot.TeleBot(TOKEN)

# Команда /start
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "Привет! Используй /list чтобы увидеть задачи.")

# Просмотр задач
@bot.message_handler(commands=['list'])
def list_tasks(message):
    try:
        response = requests.get(API_URL)
        tasks = response.json()
        
        if not tasks:
            bot.send_message(message.chat.id, "Список задач пуст.")
            return

        text = "📋 Ваши задачи:\n"
        for t in tasks:
            status = "✅" if t['status'] else "⏳"
            text += f"{status} {t['id']}. {t['title']}\n"
        
        bot.send_message(message.chat.id, text)
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка связи с сервером: {e}")

# Добавление задачи (просто текст сообщения)
@bot.message_handler(func=lambda message: True)
def add_task(message):
    task_data = {
        "title": message.text,
        "description": "Добавлено через Telegram"
    }
    try:
        response = requests.post(API_URL, json=task_data)
        if response.status_code == 201:
            bot.send_message(message.chat.id, f"🚀 Задача '{message.text}' добавлена!")
        else:
            bot.send_message(message.chat.id, "Не удалось добавить задачу.")
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка: {e}")

bot.polling(none_stop=True)