import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ==================== НАСТРОЙКИ ====================
BOT_TOKEN = "9137357021:AAHljhnNvwa-BADaeoF6KlQ2lgC83ChRk60"

AUTO_REPLY_TEXT = """Подожди я щас сплю или чем то сильно занят 
Авто ответчик Varpon"""
# =====================================================

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Бот-автоответчик Varpon запущен. Напиши что-нибудь.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Отвечаем на любое сообщение (кроме команд)
    if update.message.text and not update.message.text.startswith('/'):
        await update.message.reply_text(AUTO_REPLY_TEXT)

def main():
    print("[*] Запуск бота...")
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("[+] Бот работает. Нажми Ctrl+C для остановки.")
    app.run_polling()

if __name__ == "__main__":
    main()