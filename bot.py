import os
import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")  # Telegram numeric user ID; optional

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
log = logging.getLogger(__name__)

MENU = ReplyKeyboardMarkup(
    [
        ["👤 প্রোফাইল", "❓ সাধারণ প্রশ্ন"],
        ["📦 অর্ডার তথ্য", "💬 অ্যাডমিনের সাথে যোগাযোগ"],
        ["ℹ️ বট সম্পর্কে"]
    ],
    resize_keyboard=True
)

FAQ_TEXT = (
    "❓ সাধারণ প্রশ্ন\n\n"
    "• সেবা বা অর্ডার সম্পর্কে জানতে ‘অর্ডার তথ্য’ নির্বাচন করুন।\n"
    "• কোনো সমস্যা হলে ‘অ্যাডমিনের সাথে যোগাযোগ’ নির্বাচন করুন।\n"
    "• নিরাপত্তার জন্য কখনো PIN, OTP বা পাসওয়ার্ড পাঠাবেন না।"
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(
        f"স্বাগতম, {user.first_name or 'বন্ধু'}!\n"
        "আমি MR AUTO BOT কাস্টমার সাপোর্ট বট।\n"
        "নিচের মেনু থেকে একটি অপশন বেছে নিন।",
        reply_markup=MENU
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    user = update.effective_user
    choice = (msg.text or "").strip()

    if choice == "👤 প্রোফাইল":
        await msg.reply_text(
            f"আপনার প্রোফাইল\nনাম: {user.full_name}\n"
            f"ইউজার ID: {user.id}",
            reply_markup=MENU
        )
    elif choice == "❓ সাধারণ প্রশ্ন":
        await msg.reply_text(FAQ_TEXT, reply_markup=MENU)
    elif choice == "📦 অর্ডার তথ্য":
        await msg.reply_text(
            "অর্ডার-সংক্রান্ত তথ্যের জন্য আপনার অর্ডার নম্বরসহ "
            "অ্যাডমিনকে মেসেজ করুন। এই ডেমো বট কোনো পেমেন্ট নেয় না "
            "বা লেনদেন যাচাই করে না।",
            reply_markup=MENU
        )
    elif choice == "💬 অ্যাডমিনের সাথে যোগাযোগ":
        context.user_data["waiting_for_support"] = True
        await msg.reply_text(
            "আপনার প্রশ্ন বা সমস্যাটি লিখে পাঠান। "
            "কোনো PIN, OTP বা পাসওয়ার্ড দেবেন না।",
            reply_markup=MENU
        )
    elif choice == "ℹ️ বট সম্পর্কে":
        await msg.reply_text(
            "MR AUTO BOT — সাধারণ কাস্টমার সাপোর্ট।",
            reply_markup=MENU
        )
    elif context.user_data.get("waiting_for_support"):
        context.user_data["waiting_for_support"] = False
        if ADMIN_ID:
            try:
                await context.bot.send_message(
                    chat_id=int(ADMIN_ID),
                    text=(
                        "নতুন সাপোর্ট মেসেজ\n"
                        f"নাম: {user.full_name}\n"
                        f"ইউজার ID: {user.id}\n\n{choice}"
                    )
                )
                await msg.reply_text(
                    "আপনার বার্তা অ্যাডমিনের কাছে পাঠানো হয়েছে।",
                    reply_markup=MENU
                )
            except Exception:
                log.exception("Could not forward support message")
                await msg.reply_text(
                    "বার্তা পাঠানো যায়নি। পরে আবার চেষ্টা করুন।",
                    reply_markup=MENU
                )
        else:
            await msg.reply_text(
                "অ্যাডমিন যোগাযোগ এখনো সেটআপ করা হয়নি।",
                reply_markup=MENU
            )
    else:
        await msg.reply_text(
            "মেনু থেকে একটি অপশন বেছে নিন অথবা /start লিখুন।",
            reply_markup=MENU
        )

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
