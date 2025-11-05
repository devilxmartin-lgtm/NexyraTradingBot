import logging
import os
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, InputFile
import database
from config import BOT_TOKEN

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Check token presence
if BOT_TOKEN == "8497243400:AAHEWY2hTG6_6wbVWVB-z1JmUqCtaVbi61I" or not BOT_TOKEN:
    logger.warning("BOT_TOKEN is not set. Please set BOT_TOKEN env var or edit config.py before running.")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

# Initialize DB
database.init_db()

# ---------- Utilities ----------
def main_menu():
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("💳 Choose Plan", callback_data="choose_plan"),
        InlineKeyboardButton("📈 Results", callback_data="results"),
        InlineKeyboardButton("ℹ️ Information", callback_data="info"),
        InlineKeyboardButton("🤝 Affiliate", callback_data="affiliate"),
        InlineKeyboardButton("📬 Contact", callback_data="contact"),
    )
    return keyboard

# ---------- Handlers ----------
@dp.message_handler(commands=['start'])
async def cmd_start(message: types.Message):
    # save user to DB
    try:
        database.add_or_update_user(message.from_user)
        database.log_action(message.from_user.id, "start", "")
    except Exception as e:
        logger.exception("Failed to write user to DB: %s", e)

    # send logo + welcome text
    assets_path = os.path.join(os.path.dirname(__file__), 'assets', 'logo.jpg')
    if os.path.exists(assets_path):
        photo = InputFile(assets_path)
        await message.answer_photo(photo, caption=(
            "💠 *Welcome to NexyraTrading* 💠\n\n"
            "Where professionals meet precision.\n"
            "Gain access to elite trading strategies, verified results, and members-only tools.\n\n"
            "Choose your next step below 👇"
        ), parse_mode='Markdown')
    else:
        await message.answer("💠 *Welcome to NexyraTrading* 💠\n\n"
                             "Where professionals meet precision.\n"
                             "Gain access to elite trading strategies, verified results, and members-only tools.\n\n"
                             "Choose your next step below 👇", parse_mode='Markdown')
    await message.answer("", reply_markup=main_menu())

@dp.callback_query_handler(lambda c: c.data == 'choose_plan')
async def choose_plan(callback: types.CallbackQuery):
    database.log_action(callback.from_user.id, 'choose_plan')
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("🥉 Basic", callback_data="plan_basic"),
        InlineKeyboardButton("🥈 Standard", callback_data="plan_standard"),
        InlineKeyboardButton("🥇 Premium", callback_data="plan_premium"),
        InlineKeyboardButton("🏠 Home", callback_data="home"),
    )
    await callback.message.edit_text("Select your access level below 👇", reply_markup=keyboard)

@dp.callback_query_handler(lambda c: c.data.startswith('plan_'))
async def plan_details(callback: types.CallbackQuery):
    plan = callback.data.split('_')[1]
    database.log_action(callback.from_user.id, f'view_plan_{plan}')
    if plan == 'basic':
        text = ("🥉 *BASIC PLAN*\n\n"
                "🔸 Access to limited updates\n"
                "🔸 Community chat\n"
                "🔸 Weekly insights\n\n"
                "💰 Price: $20 / month")
        pay_callback = 'pay_basic'
    elif plan == 'standard':
        text = ("🥈 *STANDARD PLAN*\n\n"
                "🔹 Full access to all trading signals\n"
                "🔹 Private discussions\n"
                "🔹 Standard support\n\n"
                "💰 Price: $40 / month")
        pay_callback = 'pay_standard'
    else:
        text = ("🥇 *PREMIUM PLAN*\n\n"
                "💎 All-access pass to NexyraTrading\n"
                "💎 VIP real-time signals\n"
                "💎 Exclusive strategies\n"
                "💎 Priority support\n\n"
                "💰 Price: $60 / month")
        pay_callback = 'pay_premium'

    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("💳 Proceed to Payment", callback_data=pay_callback),
        InlineKeyboardButton("🔙 Back", callback_data="choose_plan"),
        InlineKeyboardButton("🏠 Home", callback_data="home"),
    )
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='Markdown')

@dp.callback_query_handler(lambda c: c.data.startswith('pay_'))
async def payment_section(callback: types.CallbackQuery):
    plan_name = callback.data.split('_')[1]
    database.log_action(callback.from_user.id, f'pay_{plan_name}')
    prices = {'basic': '20', 'standard': '40', 'premium': '60'}
    price = prices.get(plan_name, '0')
    text = (f"💳 *Payment Instructions*\n\n"
            f"Please send *${price}* to the account below:\n"
            f"💼 [Add your payment details here]\n\n"
            "📸 After payment, upload a *screenshot* of your transaction here.\n"
            "Once verified, your access will be activated.\n\n"
            "Thank you for choosing *NexyraTrading* 💠")
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("📤 Upload Screenshot", callback_data="upload_screenshot"),
        InlineKeyboardButton("🏠 Home", callback_data="home"),
    )
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='Markdown')

@dp.callback_query_handler(lambda c: c.data == 'upload_screenshot')
async def upload_screenshot(callback: types.CallbackQuery):
    database.log_action(callback.from_user.id, 'upload_screenshot')
    await callback.message.edit_text("📸 Please upload your payment screenshot below.\n\nYour payment will be reviewed within 24 hours.", parse_mode='Markdown')

@dp.callback_query_handler(lambda c: c.data == 'info')
async def info_section(callback: types.CallbackQuery):
    database.log_action(callback.from_user.id, 'info')
    text = ("ℹ️ *About NexyraTrading*\n\n"
            "We are a professional trading network focused on verified strategies and real results.\n"
            "Members receive private updates, signals, and trading insights directly inside Telegram.")
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(InlineKeyboardButton("🏠 Home", callback_data="home"))
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='Markdown')

@dp.callback_query_handler(lambda c: c.data == 'results')
async def results_section(callback: types.CallbackQuery):
    database.log_action(callback.from_user.id, 'results')
    text = ("📈 *Recent Performance*\n\n"
            "✅ Weekly gain: +18%\n"
            "📊 Members’ feedback: Excellent\n"
            "🔥 Next update: coming soon...\n\n"
            "Join NexyraTrading and stay ahead of the market.")
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(InlineKeyboardButton("💳 Choose Plan", callback_data="choose_plan"),
                 InlineKeyboardButton("🏠 Home", callback_data="home"))
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='Markdown')

@dp.callback_query_handler(lambda c: c.data == 'contact')
async def contact_section(callback: types.CallbackQuery):
    database.log_action(callback.from_user.id, 'contact')
    text = ("📬 *Contact Support*\n\n"
            "If you have any questions or need help with your subscription, reach out to:\n"
            "🔗 @YourAdminUsername")
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(InlineKeyboardButton("🏠 Home", callback_data="home"))
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='Markdown')

@dp.callback_query_handler(lambda c: c.data == 'affiliate')
async def affiliate_section(callback: types.CallbackQuery):
    database.log_action(callback.from_user.id, 'affiliate')
    text = ("🤝 *Affiliate Program*\n\n"
            "Invite traders to NexyraTrading and earn rewards.\n\n"
            "Each new verified member referred through your link grants bonuses and discounts.\n\n"
            "Your link:\n"
            "🔗 t.me/NexyraTradingBot?start=ref123")
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(InlineKeyboardButton("🏠 Home", callback_data="home"))
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='Markdown')

@dp.callback_query_handler(lambda c: c.data == 'home')
async def go_home(callback: types.CallbackQuery):
    database.log_action(callback.from_user.id, 'home')
    await callback.message.edit_text("💠 Welcome back to NexyraTrading\n\nSelect your next step below 👇", reply_markup=main_menu(), parse_mode='Markdown')

# Handle photos (for screenshot uploads)
@dp.message_handler(content_types=['photo', 'document'])
async def handle_docs(message: types.Message):
    # Save the file locally for admin review and log action
    try:
        file_info = await bot.get_file(message.photo[-1].file_id if message.photo else message.document.file_id)
        file_path = file_info.file_path
        downloaded = await bot.download_file(file_path)
        save_dir = os.path.join(os.path.dirname(__file__), 'uploads')
        os.makedirs(save_dir, exist_ok=True)
        filename = f"screenshot_{message.from_user.id}_{int(os.path.getmtime(__file__))}.jpg"
        dest = os.path.join(save_dir, filename)
        with open(dest, 'wb') as f:
            f.write(downloaded.read())
        database.log_action(message.from_user.id, 'uploaded_screenshot', filename)
        await message.reply("Thank you — your screenshot was received and will be reviewed.")
    except Exception as e:
        logger.exception("Failed to save uploaded file: %s", e)
        await message.reply("There was an error receiving your file. Please try again.")

# -------------------- Admin command example --------------------
@dp.message_handler(commands=['members'])
async def cmd_members(message: types.Message):
    # IMPORTANT: In a real setup you should restrict this to admin users only.
    users = database.get_users(limit=200)
    lines = [f"{u['telegram_id']} - {u.get('username') or u.get('first_name')}" for u in users]
    text = "Registered users:\n" + ("\n".join(lines) if lines else "(no users yet)")
    await message.reply(text)

# -------------------- Start polling --------------------
if __name__ == '__main__':
    logger.info("Starting NexyraTrading bot...")
    executor.start_polling(dp, skip_updates=True)
