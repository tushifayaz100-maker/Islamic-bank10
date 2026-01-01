# bot.py
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler, MessageHandler, filters

# ----------------- CONFIG -----------------
BOT_TOKEN = "7683783005:AAEW-ou8ynnTaGWMjmogfaSdLZFMwcW11a8"  # replace with your bot token
ADMIN_USERNAME = "theebu001"
DB_FILE = "users.json"

# ----------------- HELPER FUNCTIONS -----------------
def load_users():
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    with open(DB_FILE, "w") as f:
        json.dump(users, f, indent=2)

def get_user(username):
    users = load_users()
    return users.get(username)

def is_admin(username):
    return username == ADMIN_USERNAME

# ----------------- START -----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📝 Register", callback_data="register")],
        [InlineKeyboardButton("🔑 Login", callback_data="login")],
        [InlineKeyboardButton("💬 Support", callback_data="support")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("📌 Welcome to CD Bank\nPlease Register or Login", reply_markup=reply_markup)

# ----------------- CALLBACK HANDLER -----------------
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    chat_id = query.message.chat_id
    context.user_data["chat_id"] = chat_id

    if data == "register":
        await context.bot.send_message(chat_id, "📝 Enter a username for registration:")
        context.user_data["action"] = "register_username"
    elif data == "login":
        await context.bot.send_message(chat_id, "🔑 Enter your username to login:")
        context.user_data["action"] = "login_username"
    elif data == "support":
        await context.bot.send_message(chat_id, "💬 Support contact: @theebu001")

# ----------------- MESSAGE HANDLER -----------------
async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    chat_id = update.message.chat_id
    users = load_users()
    action = context.user_data.get("action")

    # ----- REGISTER FLOW -----
    if action == "register_username":
        if text in users:
            await update.message.reply_text("❌ Username already exists. Try another.")
        else:
            context.user_data["reg_username"] = text
            await update.message.reply_text("🔐 Enter password:")
            context.user_data["action"] = "register_password"
    elif action == "register_password":
        username = context.user_data.get("reg_username")
        users[username] = {
            "password": text,
            "balance": 0,
            "kyc_status": "Not Submitted",
            "transactions": []
        }
        save_users(users)
        await update.message.reply_text(f"✅ Registered & logged in as {username}")
        context.user_data["username"] = username
        context.user_data["action"] = None
        await show_user_menu(update, context)

    # ----- LOGIN FLOW -----
    elif action == "login_username":
        if text not in users:
            await update.message.reply_text("❌ Username not found. Please register first.")
        else:
            context.user_data["login_username"] = text
            await update.message.reply_text("🔐 Enter password:")
            context.user_data["action"] = "login_password"
    elif action == "login_password":
        username = context.user_data.get("login_username")
        if users[username]["password"] != text:
            await update.message.reply_text("❌ Incorrect password.")
        else:
            context.user_data["username"] = username
            await update.message.reply_text(f"✅ Logged in as {username}")
            context.user_data["action"] = None
            await show_user_menu(update, context)

# ----------------- USER MENU -----------------
async def show_user_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = context.user_data.get("username")
    chat_id = context.user_data.get("chat_id")
    if not username:
        return
    keyboard = [
        [InlineKeyboardButton("💰 Balance", callback_data="balance"), InlineKeyboardButton("💸 Send Money", callback_data="send_money")],
        [InlineKeyboardButton("📥 Deposit", callback_data="deposit"), InlineKeyboardButton("📤 Withdraw", callback_data="withdraw")],
        [InlineKeyboardButton("📜 History", callback_data="history"), InlineKeyboardButton("📝 KYC", callback_data="kyc")],
        [InlineKeyboardButton("💳 Card Info", callback_data="card"), InlineKeyboardButton("💻 Stake", callback_data="stake")],
        [InlineKeyboardButton("💼 Loan", callback_data="loan"), InlineKeyboardButton("📱 Mobile Recharge", callback_data="recharge")],
        [InlineKeyboardButton("🚪 Logout", callback_data="logout")]
    ]
    # If admin, add admin buttons
    if is_admin(username):
        keyboard.append([
            InlineKeyboardButton("🛠 Admin Panel", callback_data="admin_panel")
        ])
    reply_markup = InlineKeyboardMarkup(keyboard)
    await context.bot.send_message(chat_id, f"Welcome {username} 👋\nSelect an option:", reply_markup=reply_markup)

# ----------------- MAIN -----------------
if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    print("Bot is running...")
    app.run_polling()