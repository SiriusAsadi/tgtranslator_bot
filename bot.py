# filename: todo_bot.py
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import json
import os

DATA_FILE = "todos.json"

# Har bir userning todo'lari shu faylda saqlanadi
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

todos = load_data()

# 🔹 /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Bu sizning shaxsiy To-Do List botingiz ✅\n\n"
        "Buyruqlar:\n"
        "/add <ish> — yangi ish qo‘shish\n"
        "/list — ishlar ro‘yxatini ko‘rish\n"
        "/done <raqam> — bajarilgan ishni o‘chirish\n"
        "/clear — hamma ishlarni o‘chirish\n"
    )

# 🔹 /add <matn>
async def add_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    task = " ".join(context.args)
    if not task:
        await update.message.reply_text("Ish matnini yozing. Masalan: /add dars tayyorlash")
        return

    todos.setdefault(chat_id, []).append(task)
    save_data(todos)
    await update.message.reply_text(f"✅ Qo‘shildi: {task}")

# 🔹 /list
async def list_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    user_tasks = todos.get(chat_id, [])
    if not user_tasks:
        await update.message.reply_text("Sizda hali ishlar yo‘q. /add yordamida qo‘shing.")
        return

    text = "\n".join([f"{i+1}. {task}" for i, task in enumerate(user_tasks)])
    await update.message.reply_text(f"📝 Sizning ishlaringiz:\n\n{text}")

# 🔹 /done <raqam>
async def done_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    if chat_id not in todos or not todos[chat_id]:
        await update.message.reply_text("Sizda bajarilmagan ish yo‘q.")
        return

    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Masalan: /done 2 (2-ish bajarildi degani)")
        return

    index = int(context.args[0]) - 1
    user_tasks = todos[chat_id]

    if 0 <= index < len(user_tasks):
        done_task = user_tasks.pop(index)
        save_data(todos)
        await update.message.reply_text(f"✅ Bajarildi: {done_task}")
    else:
        await update.message.reply_text("Noto‘g‘ri raqam kiritildi.")

# 🔹 /clear
async def clear_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    todos[chat_id] = []
    save_data(todos)
    await update.message.reply_text("♻️ Hamma ishlar o‘chirildi.")

# ⚙️ Asosiy funksiya
def main():
    TOKEN = "8299662828:AAG1W6LSWC_ncUYT2EYmPBpZnuWa9TbNaD0"
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add_task))
    app.add_handler(CommandHandler("list", list_tasks))
    app.add_handler(CommandHandler("done", done_task))
    app.add_handler(CommandHandler("clear", clear_tasks))

    app.run_polling()

if __name__ == "__main__":
    main()
