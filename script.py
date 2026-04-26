import threading
import telebot
import sqlite3
import random
import string
import logging
import os
import settings
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

db_lock = threading.Lock()
CURRENCIES = ["TON", "USDT", "RUB", "USD", "Stars", "BYN", "UAH"]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE = os.path.join(BASE_DIR, "image", "image.jpg")
DB = os.path.join(BASE_DIR, "deals.db")
LOG_DIR = os.path.join(BASE_DIR, "../logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, "bot.log"),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

bot = telebot.TeleBot(settings.BOT_TOKEN, parse_mode="HTML")
user_state = {}

# ---------- ЯЗЫКИ ----------
LANGUAGES = {
    "ru": {
        "welcome": "<b>Kaspersky Gifts — самая безопасная площадка для сделок в Telegram</b>\n\n<pre>\n▰ Автоматические сделки с НФТ и подарками.\n▰ Полная защита обеих сторон.\n▰ Средства заморожены до подтверждения.\n▰ Передача через менеджера: @KasperskyGiftSupport.\n</pre>\n\n<b>6500+ сделок · оборот $48,200</b>\n\n<i>Выберите действие ниже</i>",
        "create": "📝 Создать сделку",
        "profile": "👤 Профиль",
        "deposit": "💰 Пополнить",
        "my_deals": "📋 Мои сделки",
        "language": "🌐 Язык",
        "top_sellers": "🏆 Топ продавцов",
        "referrals": "👥 Рефералы",
        "requisites": "💳 Реквизиты",
        "support": "🆘 Техподдержка",
        "back": "◀️ Назад",
        "balance_title": "💰 <b>Баланс</b>",
        "profile_text": "👤 <b>Профиль</b>\n━━━━━━━━━━━━━━━\n◾️ID: <code>{uid}</code>\n👤 Имя: {name}\n✅ Сделок: <b>{deals}</b>",
        "my_deals_text": "📋 <b>Мои сделки</b>\n\n",
        "sales": "📦 Продажи:",
        "purchases": "🛒 Покупки:",
        "no_deals": "У вас пока нет сделок.",
        "top_sellers_text": "🏆 <b>Топ продавцов</b>\n\n1. 🥇 \"@hac***k\" — 8.200$·312 сделок\n2. 🥈 \"@zzz***ls\" — $6380 · 278 сделок\n3. 🥉 \"@yer***p\" — $5910 · 241 сделок\n4.\"@kr***na\" — $4290 · 198 сделок\n5.\"@pe***ko\" — $3870 · 175 сделок\n6.\"@se***ev\" — $3240 · 152 сделок\n7.\"@an***va\" — $2810 · 134 сделок\n8.\"@vi***or\" — $2390 · 117 сделок\n9.\"@dm***iy\" — $1970 · 98 сделок\n10.\"@ni***la\" — $1540 · 83 сделок\n\n<b>🧮 500+ сделок · оборот $48,200</b>\n<b>Стань лучшим — продавай больше!</b>",
        "requisites_text": "🔐 <b>Мои реквизиты</b>\n\n💳 <b>Карта / Телефон:</b>\n{card}\n\n💎 <b>TON:</b>\n{ton}\n\n⭐ <b>Звёзды:</b>\n{stars}",
        "add_card": "▪️ Добавить карту/телефон",
        "add_ton": "▪️ Добавить TON",
        "add_stars": "▪️ Добавить Звёзды",
        "delete_all": "🗑 Удалить все реквизиты",
        "referrals_text": "👥 <b>Реферальная программа</b>\n\n🔗 Ваша реферальная ссылка:\n<code>{link}</code>\n\n👥 Приглашено: {count}\n✨ Бонус: 5% от комиссии сделок рефералов",
        "language_text": "🌐 <b>Выбор языка</b>\n\nВыберите язык:",
        "deal_created": "✅ <b>Сделка #{deal_id} создана!</b>\n\n💰 Сумма: {amount} {currency}\n📜 Что продаётся: {description}\n👤 Покупатель: {buyer}\n\n🔗 <b>Ссылка для покупателя:</b>\n<code>https://t.me/{bot_username}?start={deal_id}</code>\n\n▪️ Сохраните тег сделки: #{deal_id}",
        "deal_pay_request": "💳 <b>Сделка #{deal_id}</b>\n\n👤 Продавец: {seller}\n👤 Покупатель: {buyer}\n🛍 Товар: {desc}\n💰 Сумма: {amount} {currency}\n\n👇 Нажмите «Оплатить», если согласны.",
        "insufficient_funds": "❌ Недостаточно средств! Ваш баланс: {balance}",
        "payment_success": "✅ Оплата прошла успешно! Ожидайте передачи товара.",
        "deal_paid_notify_seller": "✅ Сделка #{deal_id} оплачена! Передайте товар менеджеру @KasperskyGiftSupport.\nПосле передачи ожидайте вывод средств в течение 3-7 минут\n<b>Сверяйте username менеджера!</b>",
        "admin_confirm": "💎 Сделка #{deal_id} оплачена. Ожидает подтверждения от менеджера.",
        "deal_completed_seller": "✅ Сделка #{deal_id} завершена! Вам начислено {amount} {currency} (комиссия {commission} {currency}).",
        "deal_disputed": "❌ Сделка закрыта неуспешно (спор). Свяжитесь с поддержкой.",
        "deal_closed": "❌ Сделка уже закрыта",
        "deal_waiting_paid": "⚠️ Сделка ожидает подтверждения получения товара.",
        "cant_pay_own": "❌ Вы не можете оплатить свою сделку",
        "deal_not_found": "❌ Сделка не найдена",
        "deal_inactive": "❌ Сделка уже неактивна",
        "enter_amount": "💰 <b>Введите сумму в {currency}</b>\n\n📝 Пример: <code>100</code>",
        "enter_stars": "⭐ <b>Введите количество звёзд</b>\n\n📝 Пример: <code>500</code>",
        "enter_premium_months": "👑 <b>Telegram Premium</b>\n\n📝 <b>Укажите количество месяцев</b>\n\n💡 <code>1 месяц = 150 Stars</code>",
        "enter_crypto_usdt": "💎 <b>Введите сумму в USDT</b>\n\n📝 Пример: <code>100</code>",
        "enter_crypto_ton": "💰 <b>Введите сумму в TON</b>\n\n📝 Пример: <code>5</code>",
        "enter_link": "🔗 <b>Вставьте ссылку на NFT-подарок</b>\n\n📝 Пример: <code>https://t.me/nft/example</code>",
        "enter_nft_username": "👤 <b>Введите NFT-username</b>\n\n📝 Пример: <code>@username</code>",
        "choose_currency_deal": "💎 <b>Выберите валюту для сделки</b>",
        "ask_buyer_username": "👤 <b>Укажите username покупателя</b>\n\nПример: @username",
        "invalid_number": "❌ Введите корректное число",
        "requisites_saved": "✅ Реквизиты для {type} сохранены!",
        "requisites_deleted": "✅ Все реквизиты удалены.",
        "support_text": "🆘 Техническая поддержка:",
        "choose_type": "🎯 <b>Выберите тип сделки</b>",
    },
    "en": {
        "welcome": "<b>Kaspersky Gifts — the safest platform for deals in Telegram</b>\n\n<pre>\n▰ Automatic deals with NFTs and gifts.\n▰ Full protection for both parties.\n▰ Funds frozen until confirmation.\n▰ Transfer via manager: @KasperskyGiftSupport.\n</pre>\n\n<b>6500+ deals · turnover $48,200</b>\n\n<i>Choose action below</i>",
        "create": "📝 Create deal",
        "profile": "👤 Profile",
        "deposit": "💰 Deposit",
        "my_deals": "📋 My deals",
        "language": "🌐 Language",
        "top_sellers": "🏆 Top sellers",
        "referrals": "👥 Referrals",
        "requisites": "💳 Requisites",
        "support": "🆘 Support",
        "back": "◀️ Back",
        "balance_title": "💰 <b>Balance</b>",
        "profile_text": "👤 <b>Profile</b>\n━━━━━━━━━━━━━━━\n◾️ID: <code>{uid}</code>\n👤 Name: {name}\n✅ Deals: <b>{deals}</b>",
        "my_deals_text": "📋 <b>My deals</b>\n\n",
        "sales": "📦 Sales:",
        "purchases": "🛒 Purchases:",
        "no_deals": "You have no deals yet.",
        "top_sellers_text": "🏆 <b>Top sellers</b>\n\n1. 🥇 \"@hac***k\" — $8,200·312 deals\n2. 🥈 \"@zzz***ls\" — $6,380·278 deals\n3. 🥉 \"@yer***p\" — $5,910·241 deals\n4.\"@kr***na\" — $4,290·198 deals\n5.\"@pe***ko\" — $3,870·175 deals\n6.\"@se***ev\" — $3,240·152 deals\n7.\"@an***va\" — $2,810·134 deals\n8.\"@vi***or\" — $2,390·117 deals\n9.\"@dm***iy\" — $1,970·98 deals\n10.\"@ni***la\" — $1,540·83 deals\n\n<b>🧮 500+ deals · turnover $48,200</b>\n<b>Become the best — sell more!</b>",
        "requisites_text": "🔐 <b>My requisites</b>\n\n💳 <b>Card / Phone:</b>\n{card}\n\n💎 <b>TON:</b>\n{ton}\n\n⭐ <b>Stars:</b>\n{stars}",
        "add_card": "▪️ Add card/phone",
        "add_ton": "▪️ Add TON",
        "add_stars": "▪️ Add Stars",
        "delete_all": "🗑 Delete all requisites",
        "referrals_text": "👥 <b>Referral program</b>\n\n🔗 Your referral link:\n<code>{link}</code>\n\n👥 Invited: {count}\n✨ Bonus: 5% of referral deals commission",
        "language_text": "🌐 <b>Language selection</b>\n\nChoose language:",
        "deal_created": "✅ <b>Deal #{deal_id} created!</b>\n\n💰 Amount: {amount} {currency}\n📜 Item: {description}\n👤 Buyer: {buyer}\n\n🔗 <b>Link for buyer:</b>\n<code>https://t.me/{bot_username}?start={deal_id}</code>\n\n▪️ Save deal tag: #{deal_id}",
        "deal_pay_request": "💳 <b>Deal #{deal_id}</b>\n\n👤 Seller: {seller}\n👤 Buyer: {buyer}\n🛍 Item: {desc}\n💰 Amount: {amount} {currency}\n\n👇 Press «Pay» if you agree.",
        "insufficient_funds": "❌ Insufficient funds! Your balance: {balance}",
        "payment_success": "✅ Payment successful! Wait for the item transfer.",
        "deal_paid_notify_seller": "✅ Deal #{deal_id} paid! Transfer the item to manager @KasperskyGiftSupport.\nAfter transfer, wait for payout within 3-7 minutes.\n<b>Verify manager's username!</b>",
        "admin_confirm": "💎 Deal #{deal_id} paid. Awaiting manager confirmation.",
        "deal_completed_seller": "✅ Deal #{deal_id} completed! You received {amount} {currency} (commission {commission} {currency}).",
        "deal_disputed": "❌ Deal closed unsuccessfully (dispute). Contact support.",
        "deal_closed": "❌ Deal already closed",
        "deal_waiting_paid": "⚠️ Deal awaiting payment confirmation.",
        "cant_pay_own": "❌ You cannot pay for your own deal",
        "deal_not_found": "❌ Deal not found",
        "deal_inactive": "❌ Deal is no longer active",
        "enter_amount": "💰 <b>Enter amount in {currency}</b>\n\n📝 Example: <code>100</code>",
        "enter_stars": "⭐ <b>Enter amount of Stars</b>\n\n📝 Example: <code>500</code>",
        "enter_premium_months": "👑 <b>Telegram Premium</b>\n\n📝 <b>Enter number of months</b>\n\n💡 <code>1 month = 150 Stars</code>",
        "enter_crypto_usdt": "💎 <b>Enter amount in USDT</b>\n\n📝 Example: <code>100</code>",
        "enter_crypto_ton": "💰 <b>Enter amount in TON</b>\n\n📝 Example: <code>5</code>",
        "enter_link": "🔗 <b>Paste NFT gift link</b>\n\n📝 Example: <code>https://t.me/nft/example</code>",
        "enter_nft_username": "👤 <b>Enter NFT-username</b>\n\n📝 Example: <code>@username</code>",
        "choose_currency_deal": "💎 <b>Choose deal currency</b>",
        "ask_buyer_username": "👤 <b>Enter buyer username</b>\n\nExample: @username",
        "invalid_number": "❌ Enter a valid number",
        "requisites_saved": "✅ Requisites for {type} saved!",
        "requisites_deleted": "✅ All requisites deleted.",
        "support_text": "🆘 Technical support:",
        "choose_type": "🎯 <b>Choose deal type</b>",
    }
}

def get_lang(uid):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT lang FROM user_lang WHERE user_id=?", (uid,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else "ru"

def set_lang(uid, lang):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("INSERT INTO user_lang (user_id, lang) VALUES (?, ?) ON CONFLICT(user_id) DO UPDATE SET lang=?", (uid, lang, lang))
    conn.commit()
    conn.close()

def get_text(uid, key, **kwargs):
    lang = get_lang(uid)
    text = LANGUAGES[lang].get(key, key)
    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError:
            pass
    return text

# ---------- LOG ----------
def log(text):
    logging.info(text)
    for admin in settings.ADMINS:
        try:
            bot.send_message(admin, f"🧾 {text}")
        except:
            pass

# ---------- DB ----------
def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS deals (
            id TEXT PRIMARY KEY,
            seller_id INTEGER,
            seller_name TEXT,
            buyer_id INTEGER,
            buyer_username TEXT,
            amount REAL,
            currency TEXT,
            description TEXT,
            payment TEXT,
            deal_type TEXT,
            network TEXT,
            status TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_stats (
            user_id INTEGER PRIMARY KEY,
            success_count INTEGER DEFAULT 0
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_balance (
            user_id INTEGER,
            currency TEXT,
            balance REAL DEFAULT 0,
            PRIMARY KEY (user_id, currency)
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_requisites (
            user_id INTEGER PRIMARY KEY,
            card_requisites TEXT DEFAULT '',
            ton_requisites TEXT DEFAULT '',
            stars_requisites TEXT DEFAULT ''
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS deposit_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            currency TEXT,
            amount REAL DEFAULT 0,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_lang (
            user_id INTEGER PRIMARY KEY,
            lang TEXT DEFAULT 'ru'
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS referrals (
            user_id INTEGER PRIMARY KEY,
            referrer_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Добавляем колонку buyer_id, если её нет (для старых БД)
    try:
        cur.execute("ALTER TABLE deals ADD COLUMN buyer_id INTEGER DEFAULT 0")
    except:
        pass
    conn.commit()
    conn.close()

init_db()

# ---------- UTIL ----------
def gen_id():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=9))

def init_user_balance(uid):
    with db_lock:
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        for cur_name in CURRENCIES:
            cur.execute("INSERT OR IGNORE INTO user_balance (user_id, currency, balance) VALUES (?, ?, 0)", (uid, cur_name))
        conn.commit()
        conn.close()

def get_user_stats(uid):
    with db_lock:
        conn = sqlite3.connect(DB, timeout=10)
        cur = conn.cursor()
        cur.execute("SELECT success_count FROM user_stats WHERE user_id=?", (uid,))
        row = cur.fetchone()
        if not row:
            cur.execute("INSERT INTO user_stats (user_id, success_count) VALUES (?, 0)", (uid,))
            conn.commit()
            conn.close()
            return 0
        conn.close()
        return row[0]

def add_user_stats(uid, count=1):
    with db_lock:
        conn = sqlite3.connect(DB, timeout=10)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO user_stats (user_id, success_count) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET success_count = success_count + ?
        """, (uid, count, count))
        conn.commit()
        conn.close()

def get_balance(uid):
    with db_lock:
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute("SELECT currency, balance FROM user_balance WHERE user_id=?", (uid,))
        rows = cur.fetchall()
        conn.close()
        if not rows:
            return "0"
        text = ""
        for cur_name, bal in rows:
            text += f"{cur_name}: {bal}\n"
        return text

def add_balance(uid, currency, amount):
    with db_lock:
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO user_balance (user_id, currency, balance) VALUES (?, ?, ?)
            ON CONFLICT(user_id, currency) DO UPDATE SET balance = balance + ?
        """, (uid, currency, amount, amount))
        conn.commit()
        conn.close()

def deduct_balance(uid, currency, amount):
    with db_lock:
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute("SELECT balance FROM user_balance WHERE user_id=? AND currency=?", (uid, currency))
        row = cur.fetchone()
        if not row or row[0] < amount:
            conn.close()
            return False
        cur.execute("""
            UPDATE user_balance SET balance = balance - ? WHERE user_id=? AND currency=?
        """, (amount, uid, currency))
        conn.commit()
        conn.close()
        return True

def get_referral_count(uid):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM referrals WHERE referrer_id=?", (uid,))
    count = cur.fetchone()[0]
    conn.close()
    return count

def add_referral(user_id, referrer_id):
    if referrer_id == user_id:
        return
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO referrals (user_id, referrer_id) VALUES (?, ?)", (user_id, referrer_id))
    conn.commit()
    conn.close()

def finalize_deal(uid, seller_name, buyer_username, buyer_id, amount, currency, description, deal_type):
    deal_id = gen_id()
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO deals (id, seller_id, seller_name, buyer_id, buyer_username, amount, currency, description, payment, deal_type, network, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (deal_id, uid, seller_name, buyer_id, buyer_username, amount, currency, description, "", deal_type, "", "created"))
    conn.commit()
    conn.close()
    bot.send_message(
        uid,
        get_text(uid, "deal_created",
                 deal_id=deal_id,
                 amount=amount,
                 currency=currency,
                 description=description,
                 buyer=buyer_username,
                 bot_username=bot.get_me().username),
        parse_mode="HTML"
    )
    log(f"Deal {deal_id} created by seller {uid}")

# ---------- KEYBOARDS ----------
def main_kb(uid):
    lang = get_lang(uid)
    t = LANGUAGES[lang]
    kb = InlineKeyboardMarkup(row_width=2)
    kb.row(
        InlineKeyboardButton(t["create"], callback_data="create"),
        InlineKeyboardButton(t["profile"], callback_data="profile")
    )
    kb.row(
        InlineKeyboardButton(t["deposit"], callback_data="deposit"),
        InlineKeyboardButton(t["my_deals"], callback_data="my_deals")
    )
    kb.row(
        InlineKeyboardButton(t["language"], callback_data="language"),
        InlineKeyboardButton(t["top_sellers"], callback_data="top_sellers")
    )
    kb.row(
        InlineKeyboardButton(t["referrals"], callback_data="referrals"),
        InlineKeyboardButton(t["requisites"], callback_data="requisites")
    )
    kb.row(InlineKeyboardButton(t["support"], callback_data="support"))
    return kb

def back_kb(uid):
    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton(LANGUAGES[get_lang(uid)]["back"], callback_data="back"))
    return kb

# ---------- START ----------
@bot.message_handler(commands=["start"])
def start(msg):
    uid = msg.from_user.id
    init_user_balance(uid)
    args = msg.text.split()
    if len(args) > 1:
        payload = args[1]
        if payload.startswith("ref_"):
            # Реферальная ссылка
            referrer_id = int(payload.split("_")[1])
            if referrer_id != uid:
                add_referral(uid, referrer_id)
                bot.send_message(uid, "✅ Вы стали рефералом! Теперь вам доступны бонусы.")
        else:
            # Обработка сделки
            deal_id = payload
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute("SELECT seller_id, seller_name, buyer_username, amount, currency, description, status FROM deals WHERE id=?", (deal_id,))
            deal = cur.fetchone()
            conn.close()
            if deal:
                seller_id, seller_name, buyer_username, amount, currency, description, status = deal
                if uid == seller_id:
                    bot.send_message(uid, get_text(uid, "cant_pay_own"))
                    return
                if status == "closed":
                    bot.send_message(uid, get_text(uid, "deal_closed"))
                    return
                if status == "paid":
                    bot.send_message(uid, get_text(uid, "deal_waiting_paid"))
                    return
                user_state[uid] = {"role": "buyer", "deal_id": deal_id, "amount": amount, "currency": currency}
                kb = InlineKeyboardMarkup()
                kb.row(InlineKeyboardButton("💳 " + LANGUAGES[get_lang(uid)]["deposit"], callback_data=f"pay_{deal_id}"))
                kb.row(InlineKeyboardButton(LANGUAGES[get_lang(uid)]["back"], callback_data="back"))
                bot.send_message(
                    uid,
                    get_text(uid, "deal_pay_request",
                             deal_id=deal_id,
                             seller=seller_name,
                             buyer=buyer_username,
                             desc=description,
                             amount=amount,
                             currency=currency),
                    reply_markup=kb,
                    parse_mode="HTML"
                )
                return
    styled_text = get_text(uid, "welcome")
    bot.send_photo(
        uid,
        open(IMAGE, "rb"),
        caption=styled_text,
        parse_mode="HTML",
        reply_markup=main_kb(uid)
    )

# ---------- ADMIN ----------
@bot.message_handler(commands=["adddeals"])
def admin_add_deals(msg):
    if msg.from_user.id not in settings.ADMINS:
        return
    try:
        _, uid, count = msg.text.split()
        uid = int(uid)
        count = int(count)
        add_user_stats(uid, count)
        new_count = get_user_stats(uid)
        bot.send_message(msg.chat.id, f"✅ Готово\nПользователь: {uid}\nТеперь успешных сделок: {new_count}")
    except:
        bot.send_message(msg.chat.id, "❌ Ошибка формата")

@bot.message_handler(commands=["addbal"])
def admin_add_balance(msg):
    if msg.from_user.id not in settings.ADMINS:
        return
    try:
        _, uid, currency, amount = msg.text.split()
        uid = int(uid)
        amount = float(amount)
        add_balance(uid, currency, amount)
        bot.send_message(msg.chat.id, f"✅ Баланс пополнен\n{uid}\n{currency}: +{amount}")
    except:
        bot.send_message(msg.chat.id, "❌ Формат: /addbal user_id RUB 1000")

# ---------- CALLBACKS ----------
@bot.callback_query_handler(func=lambda c: True)
def cb(c):
    uid = c.from_user.id
    lang = get_lang(uid)
    t = LANGUAGES[lang]
    try:
        # ---------------- БАЛАНС ----------------
        if c.data == "balance":
            balance = get_balance(uid)
            bot.answer_callback_query(c.id)
            kb = InlineKeyboardMarkup()
            kb.row(InlineKeyboardButton("💳 " + t["deposit"], callback_data="deposit"))
            if c.message.content_type == 'text':
                bot.edit_message_text(f"{t['balance_title']}\n━━━━━━━━━━━━━━━\n{balance}\n━━━━━━━━━━━━━━━",
                                      uid, c.message.message_id, reply_markup=kb, parse_mode="HTML")
            else:
                bot.send_message(uid, f"{t['balance_title']}\n━━━━━━━━━━━━━━━\n{balance}\n━━━━━━━━━━━━━━━",
                                 reply_markup=kb, parse_mode="HTML")

        # ---------------- ПОПОЛНЕНИЕ ----------------
        elif c.data == "deposit":
            bot.answer_callback_query(c.id)
            kb = InlineKeyboardMarkup(row_width=2)
            kb.row(
                InlineKeyboardButton("💎 TON", callback_data="depcur_TON"),
                InlineKeyboardButton("₽ Рубли", callback_data="depcur_RUB"),
                InlineKeyboardButton("⭐ Stars", callback_data="depcur_Stars")
            )
            kb.row(
                InlineKeyboardButton("💵 USDT", callback_data="depcur_USDT"),
                InlineKeyboardButton("₴ Гривны", callback_data="depcur_UAH"),
                InlineKeyboardButton("💳 Другое", callback_data="depcur_other")
            )
            kb.row(InlineKeyboardButton(t["back"], callback_data="balance"))
            if c.message.content_type == 'text':
                bot.edit_message_text("💎 <b>Выберите валюту для пополнения</b>", uid, c.message.message_id,
                                      reply_markup=kb, parse_mode="HTML")
            else:
                bot.send_message(uid, "💎 <b>Выберите валюту для пополнения</b>", reply_markup=kb, parse_mode="HTML")

        elif c.data.startswith("depcur_"):
            currency = c.data.split("_")[1]
            requisites = {
                "RUB": "💳 Сбербанк: 2200 1234 5678 9999",
                "USD": "💳 PayPal: example@mail.com",
                "USDT": "💰 TRC20: TXxxxxxxxxxxxxxxxx",
                "TON": "💰 TON: EQxxxxxxxxxxxxxxxx",
                "Stars": "⭐ Telegram Stars: @KasperskyGiftSupport",
                "other": "📩 Свяжитесь с @KasperskyGiftSupport"
            }
            text = requisites.get(currency, "Реквизиты не найдены")
            kb = InlineKeyboardMarkup()
            kb.row(InlineKeyboardButton("✅ Я отправил", callback_data=f"deposit_sent_{currency}"))
            kb.row(InlineKeyboardButton(t["back"], callback_data="deposit"))
            if c.message.content_type == 'text':
                bot.edit_message_text(
                    f"💎 <b>Пополнение {currency}</b>\n\n📤 Отправьте сумму менеджеру:\n{text}\n\nПосле отправки нажмите «Я отправил»",
                    uid, c.message.message_id, reply_markup=kb, parse_mode="HTML")
            else:
                bot.send_message(uid,
                                 f"💎 <b>Пополнение {currency}</b>\n\n📤 Отправьте сумму менеджеру:\n{text}\n\nПосле отправки нажмите «Я отправил»",
                                 reply_markup=kb, parse_mode="HTML")

        elif c.data.startswith("deposit_sent_"):
            currency = c.data.split("_")[2]
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute("SELECT id FROM deposit_requests WHERE user_id=? AND status='pending'", (uid,))
            existing = cur.fetchone()
            if existing:
                bot.answer_callback_query(c.id, "⚠️ У вас уже есть активная заявка!")
                conn.close()
                return
            cur.execute("INSERT INTO deposit_requests (user_id, currency, amount, status) VALUES (?, ?, 0, 'pending')",
                        (uid, currency))
            conn.commit()
            request_id = cur.lastrowid
            conn.close()
            for admin in settings.ADMINS:
                try:
                    kb = InlineKeyboardMarkup()
                    kb.row(InlineKeyboardButton("✅ Подтвердить", callback_data=f"confirm_deposit_{request_id}"))
                    kb.row(InlineKeyboardButton("❌ Отклонить", callback_data=f"reject_deposit_{request_id}"))
                    bot.send_message(admin,
                                     f"💎 НОВАЯ ЗАЯВКА #{request_id}\n👤 User: {uid}\n💵 Валюта: {currency}\n💰 Введите сумму:",
                                     reply_markup=kb)
                except:
                    pass
            bot.answer_callback_query(c.id, "Заявка отправлена! Ожидайте подтверждения.")
            if c.message.content_type == 'text':
                bot.edit_message_text(f"✅ Заявка #{request_id} отправлена!\nОжидайте подтверждения менеджера.", uid,
                                      c.message.message_id)
            else:
                bot.send_message(uid, f"✅ Заявка #{request_id} отправлена!\nОжидайте подтверждения менеджера.")

        # ---------------- ПРОФИЛЬ ----------------
        elif c.data == "profile":
            name = c.from_user.first_name
            deals = get_user_stats(uid)
            bot.answer_callback_query(c.id)
            bot.send_message(uid, get_text(uid, "profile_text", uid=uid, name=name, deals=deals), parse_mode="HTML")

        # ---------------- МОИ СДЕЛКИ ----------------
        elif c.data == "my_deals":
            bot.answer_callback_query(c.id)
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute("SELECT id, amount, currency, status FROM deals WHERE seller_id=? ORDER BY rowid DESC LIMIT 10", (uid,))
            seller_deals = cur.fetchall()
            cur.execute("SELECT id, amount, currency, status FROM deals WHERE buyer_id=? ORDER BY rowid DESC LIMIT 10", (uid,))
            buyer_deals = cur.fetchall()
            conn.close()
            text = t["my_deals_text"]
            if seller_deals:
                text += t["sales"] + "\n"
                for deal in seller_deals[:5]:
                    deal_id, amount, currency, status = deal
                    emoji = "✅" if status == "completed" else "⏳" if status == "paid" else "🕐"
                    text += f"{emoji} #{deal_id}: {amount} {currency}\n"
            if buyer_deals:
                text += "\n" + t["purchases"] + "\n"
                for deal in buyer_deals[:5]:
                    deal_id, amount, currency, status = deal
                    emoji = "✅" if status == "completed" else "⏳" if status == "paid" else "🕐"
                    text += f"{emoji} #{deal_id}: {amount} {currency}\n"
            if not seller_deals and not buyer_deals:
                text += t["no_deals"]
            kb = InlineKeyboardMarkup()
            kb.row(InlineKeyboardButton(t["back"], callback_data="back"))
            bot.send_message(uid, text, reply_markup=kb, parse_mode="HTML")

        # ---------------- ТОП ПРОДАВЦОВ ----------------
        elif c.data == "top_sellers":
            bot.answer_callback_query(c.id)
            text = t["top_sellers_text"]
            kb = InlineKeyboardMarkup()
            kb.row(InlineKeyboardButton(t["back"], callback_data="back"))
            bot.send_message(uid, text, reply_markup=kb, parse_mode="HTML")

        # ---------------- РЕКВИЗИТЫ ----------------
        elif c.data == "requisites":
            bot.answer_callback_query(c.id)
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute("SELECT card_requisites, ton_requisites, stars_requisites FROM user_requisites WHERE user_id=?", (uid,))
            row = cur.fetchone()
            conn.close()
            if not row:
                card = ton = stars = "❌ Не добавлены"
            else:
                card = row[0] if row[0] else "❌ Не добавлены"
                ton = row[1] if row[1] else "❌ Не добавлены"
                stars = row[2] if row[2] else "❌ Не добавлены"
            text = t["requisites_text"].format(card=card, ton=ton, stars=stars)
            kb = InlineKeyboardMarkup(row_width=1)
            kb.row(InlineKeyboardButton(t["add_card"], callback_data="add_card_requisites"))
            kb.row(InlineKeyboardButton(t["add_ton"], callback_data="add_ton_requisites"))
            kb.row(InlineKeyboardButton(t["add_stars"], callback_data="add_stars_requisites"))
            kb.row(InlineKeyboardButton(t["delete_all"], callback_data="delete_all_requisites"))
            kb.row(InlineKeyboardButton(t["back"], callback_data="back"))
            bot.send_message(uid, text, reply_markup=kb, parse_mode="HTML")

        elif c.data == "add_card_requisites":
            user_state[uid] = {"step": "add_requisites", "type": "card"}
            bot.send_message(uid,
                             "💳 Введите реквизиты для карты или телефона.\n\nПример:\n<code>Карта: 1234 5678 9012 3456</code>\nили\n<code>Телефон: +7 900 123-45-67</code>",
                             parse_mode="HTML")

        elif c.data == "add_ton_requisites":
            user_state[uid] = {"step": "add_requisites", "type": "ton"}
            bot.send_message(uid,
                             "💎 Введите TON-кошелёк.\n\nПример:\n<code>UQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA</code>",
                             parse_mode="HTML")

        elif c.data == "add_stars_requisites":
            user_state[uid] = {"step": "add_requisites", "type": "stars"}
            bot.send_message(uid,
                             "⭐ Введите реквизиты для получения Звёзд.\n\nПример:\n<code>@username</code> или <code>https://t.me/username</code>",
                             parse_mode="HTML")

        elif c.data == "delete_all_requisites":
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO user_requisites (user_id, card_requisites, ton_requisites, stars_requisites)
                VALUES (?, '', '', '') ON CONFLICT(user_id) DO
                UPDATE SET card_requisites='', ton_requisites='', stars_requisites=''
            """, (uid,))
            conn.commit()
            conn.close()
            bot.answer_callback_query(c.id, t["requisites_deleted"])
            bot.send_message(uid, t["requisites_deleted"], reply_markup=back_kb(uid))

        # ---------------- РЕФЕРАЛЫ ----------------
        elif c.data == "referrals":
            bot.answer_callback_query(c.id)
            ref_link = f"https://t.me/{bot.get_me().username}?start=ref_{uid}"
            count = get_referral_count(uid)
            text = t["referrals_text"].format(link=ref_link, count=count)
            kb = InlineKeyboardMarkup()
            kb.row(InlineKeyboardButton("📤 Поделиться ссылкой", callback_data="share_ref"))
            kb.row(InlineKeyboardButton(t["back"], callback_data="back"))
            bot.send_message(uid, text, reply_markup=kb, parse_mode="HTML")

        elif c.data == "share_ref":
            ref_link = f"https://t.me/{bot.get_me().username}?start=ref_{uid}"
            bot.send_message(uid, f"🔗 Ваша реферальная ссылка:\n<code>{ref_link}</code>", parse_mode="HTML")
            bot.answer_callback_query(c.id, "Ссылка отправлена!")

        # ---------------- ЯЗЫК ----------------
        elif c.data == "language":
            bot.answer_callback_query(c.id)
            kb = InlineKeyboardMarkup(row_width=2)
            kb.row(
                InlineKeyboardButton("🇷🇺 Русский", callback_data="set_lang_ru"),
                InlineKeyboardButton("🇬🇧 English", callback_data="set_lang_en")
            )
            kb.row(InlineKeyboardButton(t["back"], callback_data="back"))
            bot.send_message(uid, t["language_text"], reply_markup=kb, parse_mode="HTML")

        elif c.data.startswith("set_lang_"):
            new_lang = c.data.split("_")[2]
            set_lang(uid, new_lang)
            bot.answer_callback_query(c.id, f"Язык изменён / Language changed to {'English' if new_lang == 'en' else 'Русский'}")
            styled_text = get_text(uid, "welcome")
            bot.edit_message_text(styled_text, uid, c.message.message_id, reply_markup=main_kb(uid), parse_mode="HTML")

        # ---------------- НАЗАД ----------------
        elif c.data == "back":
            styled_text = get_text(uid, "welcome")
            if c.message.content_type == 'text':
                bot.edit_message_text(styled_text, uid, c.message.message_id, reply_markup=main_kb(uid), parse_mode="HTML")
            else:
                bot.send_message(uid, styled_text, reply_markup=main_kb(uid), parse_mode="HTML")

        # ---------------- ПОДТВЕРЖДЕНИЕ СДЕЛКИ (менеджер) ----------------
        elif c.data.startswith("confirm_"):
            if uid not in settings.ADMINS:
                bot.answer_callback_query(c.id, "❌ Нет прав")
                return
            deal_id = c.data.split("_")[1]
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute("SELECT seller_id, amount, currency, status FROM deals WHERE id=?", (deal_id,))
            row = cur.fetchone()
            if not row:
                bot.answer_callback_query(c.id, t["deal_not_found"])
                conn.close()
                return
            seller_id, amount, currency, status = row
            if status != "paid":
                bot.answer_callback_query(c.id, "Сделка не в статусе оплачена")
                conn.close()
                return
            commission = amount * 0.02
            seller_amount = amount - commission
            add_balance(seller_id, currency, seller_amount)
            cur.execute("UPDATE deals SET status='completed' WHERE id=?", (deal_id,))
            conn.commit()
            conn.close()
            add_user_stats(seller_id, 1)
            bot.send_message(seller_id, get_text(seller_id, "deal_completed_seller", deal_id=deal_id, amount=seller_amount, currency=currency, commission=commission))
            bot.answer_callback_query(c.id, "Сделка подтверждена, средства переведены продавцу")
            log(f"Deal {deal_id} completed by admin {uid}")

        elif c.data.startswith("reject_"):
            if uid not in settings.ADMINS:
                bot.answer_callback_query(c.id, "❌ Нет прав")
                return
            deal_id = c.data.split("_")[1]
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute("UPDATE deals SET status='disputed' WHERE id=?", (deal_id,))
            conn.commit()
            conn.close()
            bot.answer_callback_query(c.id, "Открыт спор по сделке")

        # ---------------- ОПЛАТА СДЕЛКИ (покупатель) ----------------
        elif c.data.startswith("pay_"):
            deal_id = c.data.split("_")[1]
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute("SELECT seller_id, amount, currency, status FROM deals WHERE id=?", (deal_id,))
            row = cur.fetchone()
            if not row:
                bot.answer_callback_query(c.id, t["deal_not_found"])
                conn.close()
                return
            seller_id, amount, currency, status = row
            if status != "created":
                bot.answer_callback_query(c.id, t["deal_inactive"])
                conn.close()
                return
            if not deduct_balance(uid, currency, amount):
                balance_str = get_balance(uid)
                bot.answer_callback_query(c.id, get_text(uid, "insufficient_funds", balance=balance_str), show_alert=True)
                conn.close()
                return
            cur.execute("UPDATE deals SET status='paid' WHERE id=?", (deal_id,))
            conn.commit()
            conn.close()
            bot.send_message(seller_id, get_text(seller_id, "deal_paid_notify_seller", deal_id=deal_id))
            for admin in settings.ADMINS:
                try:
                    kb = InlineKeyboardMarkup()
                    kb.row(InlineKeyboardButton("✅ Подтвердить получение товара", callback_data=f"confirm_{deal_id}"))
                    kb.row(InlineKeyboardButton("❌ Открыть спор", callback_data=f"reject_{deal_id}"))
                    bot.send_message(admin, get_text(admin, "admin_confirm", deal_id=deal_id), reply_markup=kb)
                except:
                    pass
            bot.answer_callback_query(c.id, t["payment_success"])
            try:
                bot.edit_message_reply_markup(uid, c.message.message_id, reply_markup=None)
                bot.send_message(uid, "Ожидайте, продавец передаст товар менеджеру.")
            except:
                pass

        # ---------------- СОЗДАНИЕ СДЕЛКИ ----------------
        elif c.data == "create":
            user_state[uid] = {"step": "type"}
            kb = InlineKeyboardMarkup(row_width=2)
            kb.row(
                InlineKeyboardButton("🖼 NFT-подарок", callback_data="type_nft_gift"),
                InlineKeyboardButton("⭐ Звёзды", callback_data="type_stars")
            )
            kb.row(
                InlineKeyboardButton("👤 NFT-username", callback_data="type_nft_username"),
                InlineKeyboardButton("₿ Крипта", callback_data="type_crypto")
            )
            kb.row(InlineKeyboardButton("👑 Telegram Premium", callback_data="type_premium"))
            kb.row(InlineKeyboardButton(t["back"], callback_data="back"))
            bot.send_message(uid, t["choose_type"], reply_markup=kb, parse_mode="HTML")

        elif c.data == "type_nft_gift":
            user_state[uid] = {"deal_type": "NFT-подарок", "step": "desc"}
            bot.send_message(uid, t["enter_link"], parse_mode="HTML")

        elif c.data == "type_stars":
            user_state[uid] = {"deal_type": "stars", "currency": "Stars", "step": "stars_amount"}
            bot.send_message(uid, t["enter_stars"], parse_mode="HTML")

        elif c.data == "type_nft_username":
            user_state[uid] = {"deal_type": "NFT-username", "step": "desc"}
            bot.send_message(uid, t["enter_nft_username"], parse_mode="HTML")

        elif c.data == "type_crypto":
            user_state[uid] = {"deal_type": "crypto", "step": "crypto_choice"}
            kb = InlineKeyboardMarkup(row_width=2)
            kb.row(
                InlineKeyboardButton("💎 USDT", callback_data="crypto_usdt"),
                InlineKeyboardButton("💰 TON", callback_data="crypto_ton")
            )
            kb.row(InlineKeyboardButton(t["back"], callback_data="create"))
            bot.send_message(uid, "₿ <b>Выберите криптовалюту</b>", reply_markup=kb, parse_mode="HTML")

        elif c.data == "type_premium":
            user_state[uid] = {"deal_type": "premium", "step": "premium_months"}
            bot.send_message(uid, t["enter_premium_months"], parse_mode="HTML")

        elif c.data == "crypto_usdt":
            user_state[uid]["currency"] = "USDT"
            user_state[uid]["step"] = "amount"
            bot.send_message(uid, t["enter_crypto_usdt"], parse_mode="HTML")

        elif c.data == "crypto_ton":
            user_state[uid]["currency"] = "TON"
            user_state[uid]["step"] = "amount"
            bot.send_message(uid, t["enter_crypto_ton"], parse_mode="HTML")

        elif c.data.startswith("cur_"):
            currency = c.data.split("_")[1]
            user_state[uid]["currency"] = currency
            user_state[uid]["step"] = "amount"
            bot.send_message(uid, get_text(uid, "enter_amount", currency=currency), parse_mode="HTML")

        # ---------------- ТЕХПОДДЕРЖКА ----------------
        elif c.data == "support":
            kb = InlineKeyboardMarkup()
            kb.row(InlineKeyboardButton("Написать в поддержку", url="https://t.me/KasperskyGiftSupport"))
            kb.row(InlineKeyboardButton(t["back"], callback_data="back"))
            bot.send_message(uid, t["support_text"], reply_markup=kb)

    except Exception as e:
        log(f"CALLBACK ERROR: {e}")
        print(f"Ошибка: {e}")

# ---------- TEXT HANDLER ----------
@bot.message_handler(func=lambda m: True)
def text_handler(msg):
    uid = msg.from_user.id
    text = msg.text.strip()
    state = user_state.get(uid)

    if not state:
        return

    step = state.get("step")
    lang = get_lang(uid)
    t = LANGUAGES[lang]

    # 1. Ввод описания (ссылка или username NFT)
    if step == "desc":
        state["desc"] = text
        kb = InlineKeyboardMarkup(row_width=2)
        kb.row(
            InlineKeyboardButton("⭐ Stars", callback_data="cur_Stars"),
            InlineKeyboardButton("💎 TON", callback_data="cur_TON"),
            InlineKeyboardButton("💵 USDT", callback_data="cur_USDT"),
            InlineKeyboardButton("₽ RUB", callback_data="cur_RUB")
        )
        kb.row(InlineKeyboardButton(t["back"], callback_data="create"))
        bot.send_message(uid, t["choose_currency_deal"], reply_markup=kb, parse_mode="HTML")
        return

    # 2. Ввод суммы -> затем запрос username покупателя
    if step == "amount":
        try:
            amount = float(text.replace(",", "."))
            if amount <= 0:
                raise ValueError
            state["amount"] = amount
            state["step"] = "buyer_username"
            bot.send_message(uid, t["ask_buyer_username"], parse_mode="HTML")
        except:
            bot.send_message(uid, t["invalid_number"], parse_mode="HTML")
        return

    # 3. Ввод username покупателя – финализация
    if step == "buyer_username":
        buyer_username = text.strip()
        if not buyer_username.startswith("@"):
            buyer_username = "@" + buyer_username
        # Получаем buyer_id (если пользователь с таким юзернеймом существует в базе? Пока ставим 0)
        buyer_id = 0  # можно расширить
        finalize_deal(
            uid,
            msg.from_user.first_name,
            buyer_username,
            buyer_id,
            state["amount"],
            state["currency"],
            state.get("desc", ""),
            state.get("deal_type", "")
        )
        user_state.pop(uid, None)
        return

    # 4. Звёзды: ввод количества -> затем запрос покупателя
    if step == "stars_amount":
        try:
            amount = float(text.replace(",", "."))
            if amount <= 0:
                raise ValueError
            state["amount"] = amount
            state["desc"] = f"{amount} Звёзд"
            state["currency"] = "Stars"
            state["step"] = "buyer_username"
            bot.send_message(uid, t["ask_buyer_username"], parse_mode="HTML")
        except:
            bot.send_message(uid, t["invalid_number"], parse_mode="HTML")
        return

    # 5. Premium: ввод месяцев -> затем запрос покупателя
    if step == "premium_months":
        try:
            months = int(text)
            if months <= 0:
                raise ValueError
            amount = months * 150
            state["amount"] = amount
            state["desc"] = f"Telegram Premium {months} мес. ({amount} Stars)"
            state["currency"] = "Stars"
            state["step"] = "buyer_username"
            bot.send_message(uid, t["ask_buyer_username"], parse_mode="HTML")
        except:
            bot.send_message(uid, t["invalid_number"], parse_mode="HTML")
        return

    # 6. Добавление реквизитов (карта, TON, звёзды)
    if step == "add_requisites":
        req_type = state.get("type")
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        if req_type == "card":
            cur.execute("""
                INSERT INTO user_requisites (user_id, card_requisites) VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET card_requisites=?
            """, (uid, text, text))
        elif req_type == "ton":
            cur.execute("""
                INSERT INTO user_requisites (user_id, ton_requisites) VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET ton_requisites=?
            """, (uid, text, text))
        elif req_type == "stars":
            cur.execute("""
                INSERT INTO user_requisites (user_id, stars_requisites) VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET stars_requisites=?
            """, (uid, text, text))
        conn.commit()
        conn.close()
        bot.send_message(uid, get_text(uid, "requisites_saved", type=req_type.upper()), parse_mode="HTML")
        bot.send_message(uid, "Вернуться в меню реквизитов можно через главное меню.", reply_markup=back_kb(uid))
        user_state.pop(uid, None)
        return

    # 7. Кодовое слово для оплаты (секретное слово) – не используется
    if text == settings.SECRET_WORD and state.get("role") == "buyer":
        deal_id = state["deal_id"]
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute("SELECT seller_id, amount, currency, description, status FROM deals WHERE id=?", (deal_id,))
        deal = cur.fetchone()
        if deal:
            seller_id, amount, currency, desc, current_status = deal
            if current_status == "closed":
                bot.send_message(uid, t["deal_closed"])
                conn.close()
                return
            cur.execute("UPDATE deals SET status='paid' WHERE id=?", (deal_id,))
            conn.commit()
            conn.close()
            bot.send_message(seller_id, f"✅ Оплата сделки #{deal_id} прошла успешно.\n\n💰 Сумма: {amount} {currency}\n📜 Описание: {desc}")
            log(f"Deal {deal_id} paid by buyer {uid}")
        return

# ---------- SAFE RUN ----------
print("GGsel bot started")
try:
    bot.infinity_polling()
except KeyboardInterrupt:
    print("Bot stopped manually")
except Exception as e:
    log(f"CRASH: {e}")