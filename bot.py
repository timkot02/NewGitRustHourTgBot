from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from config import BOT_TOKEN
import database as db
from datetime import datetime, timedelta
import random

# база данных
db.init_db()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username = update.effective_user.username or update.effective_user.first_name
    db.add_user(user_id, username)

    await update.message.reply_text(
        f"👋 Привет, {username}!\n\n"
        "Я Hour-Bot! 🤖\n\n"
        "Команды:\n"
        "/play - Поиграть (раз в час)\n"
        "/stats - Твоя статистика\n"
        "/help - комманды"
    )



async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_data = db.get_user_stats(user_id)

    # Если пользователя нет в базе
    if user_data[0] is None:
        db.add_user(user_id, update.effective_user.username or update.effective_user.first_name)
        user_data = db.get_user_stats(user_id)

    username, plays, total_hours, last_play = user_data

    # Проверка кд (1 час)
    if last_play:
        last_play_time = datetime.fromisoformat(last_play)
        now = datetime.now()
        time_diff = now - last_play_time

        if time_diff < timedelta(hours=1):
            remaining_time = timedelta(hours=1) - time_diff
            minutes_left = int(remaining_time.total_seconds() / 60)
            await update.message.reply_text(
                f"⏳ {username}, ты уже играл! Повтори попытку через {minutes_left} мин!"
            )
            return

    # Генерируем часы и обновляем БД
    hours_to_add = random.randint(10, 50)
    db.add_hours_to_user(user_id, hours_to_add)
    db.increment_plays(user_id)

    # данные для вывода
    _, _, new_total, _ = db.get_user_stats(user_id)

    await update.message.reply_text(
        f"🎮 {username}, ты поиграл: {hours_to_add} часов!\n\n"
        f"⏱️ Твое общее кол-во часов: {new_total}\n\n"
        f"⏳ Повтори попытку через час!"
    )


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username, plays, total_hours, _ = db.get_user_stats(user_id)

    if username is None:
        await update.message.reply_text("Сначала напиши /start!")
        return

    await update.message.reply_text(
        f"📊 Твоя статистика:\n\n"
        f"👤 Имя: {username}\n"
        f"🎮 Игр: {plays}\n"
        f"⏱️ Всего часов: {total_hours}"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "🤖 **Список доступных команд:**\n\n"
        "/start — Регистрация и приветствие\n"
        "/play — Начать играть (доступно раз в час, дает от 10 до 50 часов)\n"
        "/stats — Посмотреть свою личную статистику\n"
        "/help — Показать список комманд"
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')


if __name__ == '__main__':
    db.init_db()
    # db.migrate_db()

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("play", play))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("help", help_command))

    print("Бот запущен...")
    application.run_polling()

#to git