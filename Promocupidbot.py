import telebot
import asyncio
import aiohttp
import threading
import json
import os
import time

# 🔧 CONFIG
API_TOKEN = "8764831469:AAHP-jlKAWrZl0b5bQnMq_Zkl2eCrGlGFrA"
TON_ADDRESS = "UQD74yXMEWYykRHxW9WNUjOSpIGT2KWMZnNba8u4RL1oldvD"
TON_API_KEY = "AFZR2RGV5Q2QU7QAAAAFR2LPC7KUYDMQMKY5HZPA2IGGVKYDYJLK3QERHEMQJOSMUOWZUKA"

ADMIN_IDS = [7691071175]

CHANNEL_IDS = [
    -1003680401241,
    -1003621930441,
    -1003897217282,
    -1003379439842,
    -1003780798653
]

bot = telebot.TeleBot(API_TOKEN, parse_mode="HTML")

DATA_FILE = "data.json"

# 📂 LOAD
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}, {}, [], {}, {}
    with open(DATA_FILE, "r") as f:
        d = json.load(f)
        return d.get("users", {}), d.get("memo", {}), d.get("tx", []), d.get("promo", {}), d.get("ref", {})

# 💾 SAVE
def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump({
            "users": user_data,
            "memo": user_memo,
            "tx": list(processed_tx),
            "promo": promo_codes,
            "ref": referrals
        }, f)

user_data, user_memo, tx_list, promo_codes, referrals = load_data()
processed_tx = set(tx_list)

# 🎯 MEMO
def get_memo(uid):
    uid = str(uid)
    if uid not in user_memo:
        user_memo[uid] = f"U{uid}"
        save_data()
    return user_memo[uid]

# 🎨 MENU
def menu():
    kb = telebot.types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        telebot.types.InlineKeyboardButton("💰 Deposit", callback_data="dep"),
        telebot.types.InlineKeyboardButton("💳 Balance", callback_data="bal"),
        telebot.types.InlineKeyboardButton("📢 Post Ad", callback_data="post"),
        telebot.types.InlineKeyboardButton("🎁 Promo", callback_data="promo"),
        telebot.types.InlineKeyboardButton("🛠 Support", url="https://t.me/sescuple")
    )
    return kb

# SAFE EDIT
def safe_edit(call, text, markup=None):
    try:
        if call.message.text != text:
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)
    except:
        pass

# 🚀 START
@bot.message_handler(commands=['start'])
def start(m):
    uid = str(m.from_user.id)

    args = m.text.split()
    if len(args) > 1:
        ref_id = args[1]
        if ref_id != uid:
            referrals.setdefault(ref_id, {"count":0,"users":[]})
            if uid not in referrals[ref_id]["users"]:
                referrals[ref_id]["users"].append(uid)
                referrals[ref_id]["count"] += 1
                if referrals[ref_id]["count"] % 5 == 0:
                    user_data[ref_id] = user_data.get(ref_id, 0) + 1
                save_data()

    memo = get_memo(uid)

    text = f"""
🌟 <b>WELCOME TO AD POST BOT</b> 🌟

<b>🚀 Promote your Ads instantly across multiple channels!</b>

━━━━━━━━━━━━━━━━━━━

<b>💰 Pricing:</b>
• <b>Text Ads = $0.5</b>
• <b>Photo Ads = $1</b>
• <b>Video Ads = $1.5</b>
• <b>Sticker Ads = $1</b>

━━━━━━━━━━━━━━━━━━━

<b>🌕 Payment Method:</b>
• TON (Auto Detected)

━━━━━━━━━━━━━━━━━━━

<b>🆔 Your Deposit Memo:</b>
<code>{memo}</code>
"""
    bot.send_message(m.chat.id, text, reply_markup=menu())

# 💰 DEPOSIT
@bot.callback_query_handler(func=lambda c: c.data == "dep")
def deposit(c):
    memo = get_memo(c.from_user.id)
    safe_edit(c, f"""
💰 Send TON

<code>{TON_ADDRESS}</code>

Memo:
<code>{memo}</code>
""", menu())

# 💳 BALANCE
@bot.callback_query_handler(func=lambda c: c.data == "bal")
def balance(c):
    bal = user_data.get(str(c.from_user.id), 0)
    safe_edit(c, f"💳 Balance: ${round(bal,2)}", menu())

# 📢 POST
@bot.callback_query_handler(func=lambda c: c.data == "post")
def post(c):
    safe_edit(c, "📩 Send your ad")

# 🎁 PROMO (BIG MESSAGE)
@bot.callback_query_handler(func=lambda c: c.data == "promo")
def promo_menu(c):
    kb = telebot.types.InlineKeyboardMarkup()
    kb.add(
        telebot.types.InlineKeyboardButton("🎟 Enter Code", callback_data="code"),
        telebot.types.InlineKeyboardButton("👥 Referral", callback_data="ref")
    )

    text = """
🎁 <b>PROMO & REWARD SYSTEM</b> 🎁

━━━━━━━━━━━━━━━━━━━━

<b>🔥 GET FREE BALANCE USING PROMO CODES</b>

• Admin generated codes  
• Valid 24 hours ⏳  
• Instant credit 💸  

━━━━━━━━━━━━━━━━━━━━

<b>👥 REFERRAL SYSTEM</b>

• 5 invites = $1 💰  
• Unlimited earning 🚀  

━━━━━━━━━━━━━━━━━━━━

<b>⚡ START EARNING NOW</b>
"""
    safe_edit(c, text, kb)

# ✅ ADMIN PROMO CREATE
@bot.message_handler(commands=['promo'])
def create_promo(m):
    if m.from_user.id not in ADMIN_IDS:
        return bot.reply_to(m, "❌ Not admin")

    try:
        _, code, amount = m.text.split()
        promo_codes[code] = {"amount": float(amount), "time": time.time()}
        save_data()
        bot.reply_to(m, f"✅ Promo Created\nCode: {code}\nAmount: ${amount}")
    except:
        bot.reply_to(m, "Usage: /promo CODE AMOUNT")

# =============================================
# ✅ FIXED: PROMO CODE BUTTON HANDLER
# =============================================
@bot.callback_query_handler(func=lambda c: c.data == "code")
def promo_code_entry(c):
    uid = str(c.from_user.id)
    # Mark user as waiting for promo code input
    waiting_promo[uid] = True
    save_data()
    bot.send_message(c.message.chat.id, "🎟 <b>Enter Promo Code:</b>\n\nSend the promo code below:")
    bot.answer_callback_query(c.id)

# =============================================
# ✅ FIXED: HANDLE PROMO CODE TEXT INPUT
# =============================================
@bot.message_handler(func=lambda m: str(m.from_user.id) in waiting_promo and waiting_promo[str(m.from_user.id)] == True)
def apply_promo(m):
    uid = str(m.from_user.id)
    code = m.text.strip()

    # Check if user already used this code
    user_used_codes = user_memo.get(f"used_{uid}", [])

    if code in user_used_codes:
        bot.reply_to(m, "❌ <b>You already used this promo code!</b>")
        waiting_promo[uid] = False
        save_data()
        return

    data = promo_codes.get(code)
    if not data:
        bot.reply_to(m, "❌ <b>Invalid promo code!</b>")
        waiting_promo[uid] = False
        save_data()
        return

    # Check if expired (>24 hours)
    if time.time() - data["time"] > 86400:
        del promo_codes[code]
        save_data()
        bot.reply_to(m, "❌ <b>Promo code expired!</b>")
        waiting_promo[uid] = False
        save_data()
        return

    # Apply promo - credit balance
    user_data[uid] = user_data.get(uid, 0) + data["amount"]

    # Mark code as used by this user
    if f"used_{uid}" not in user_memo:
        user_memo[f"used_{uid}"] = []
    user_memo[f"used_{uid}"].append(code)

    # Delete the code so it can't be used again
    del promo_codes[code]

    waiting_promo[uid] = False
    save_data()

    bot.reply_to(m, f"✅ <b>Promo Applied!</b>\n+${data['amount']} credited to your balance 💰")

# =============================================
# ✅ FIXED: REFERRAL BUTTON HANDLER
# =============================================
@bot.callback_query_handler(func=lambda c: c.data == "ref")
def referral_info(c):
    uid = str(c.from_user.id)
    ref_data = referrals.get(uid, {"count": 0, "users": []})
    invite_count = ref_data["count"]
    bot_username = bot.get_me().username

    # Calculate how many needed for next $1 reward
    remaining = 5 - (invite_count % 5)
    if remaining == 5:
        remaining = 5

    text = f"""
👥 <b>REFERRAL SYSTEM</b> 👥

━━━━━━━━━━━━━━━━━━━━

<b>📊 Total Invites: {invite_count}</b>
<b>💰 Earned: ${invite_count // 5}</b>

━━━━━━━━━━━━━━━━━━━━

<b>🔗 Your Referral Link:</b>
<code>https://t.me/{bot_username}?start={uid}</code>

━━━━━━━━━━━━━━━━━━━━

<b>📌 How it works:</b>
• Invite <b>NEW</b> users (who never started the bot before)
• <b>5 invites = $1</b> 🎯
• Send your link to earn more! 🚀

━━━━━━━━━━━━━━━━━━━━

<b>⚡ {remaining} more invite(s) for next reward!</b>
"""
    safe_edit(c, text, menu())

# =============================================
# 📩 HANDLE ADS
# =============================================
@bot.message_handler(content_types=['text','photo','video','sticker'])
def handle(m):
    uid = str(m.from_user.id)
    bal = user_data.get(uid, 0)

    price = 0
    if m.text: price = 0.5
    elif m.photo: price = 1
    elif m.video: price = 1.5
    elif m.sticker: price = 1

    if bal < price:
        return bot.reply_to(m, "❌ Not enough balance")

    user_data[uid] -= price
    save_data()

    sent = []
    for ch in CHANNEL_IDS:
        try:
            msg = bot.copy_message(ch, m.chat.id, m.message_id)
            sent.append((ch, msg.message_id))
        except:
            pass

    threading.Thread(target=lambda: (time.sleep(86400), [bot.delete_message(c, m) for c,m in sent])).start()

    bot.reply_to(m, f"✅ Posted in {len(sent)} channels")

# 💲 PRICE
async def get_price():
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get("https://api.coingecko.com/api/v3/simple/price?ids=the-open-network&vs_currencies=usd") as r:
                return (await r.json())["the-open-network"]["usd"]
    except:
        return 2

# 🔥 AUTO PAYMENT
async def check_ton():
    url = f"https://tonapi.io/v2/blockchain/accounts/{TON_ADDRESS}/transactions"
    headers = {"Authorization": f"Bearer {TON_API_KEY}"}

    async with aiohttp.ClientSession() as s:
        while True:
            try:
                price = await get_price()
                async with s.get(url, headers=headers) as r:
                    data = await r.json()

                    for tx in data.get("transactions", []):
                        h = tx.get("hash")
                        if not h or h in processed_tx:
                            continue

                        msg = tx.get("in_msg")
                        if not msg:
                            continue

                        memo = msg.get("message", "")
                        if msg.get("decoded_body"):
                            memo = msg["decoded_body"].get("text", memo)

                        amount = int(msg.get("value", 0)) / 1e9
                        if amount <= 0:
                            continue

                        for uid, um in user_memo.items():
                            if um in memo:
                                usd = amount * price
                                user_data[uid] = user_data.get(uid, 0) + usd
                                processed_tx.add(h)
                                save_data()

                                link = f"https://tonviewer.com/transaction/{h}"

                                bot.send_message(uid, f"""
💰 <b>PAYMENT RECEIVED</b>

TON: <b>{amount}</b>
USD: <b>${round(usd,2)}</b>

🔗 <a href="{link}">View Transaction</a>

✅ Balance Updated
""")
            except Exception as e:
                print("ERR:", e)

            await asyncio.sleep(6)

def run():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(check_ton())

# ✅ NEW: Waiting state for promo code input
waiting_promo = {}

# Restore waiting_promo from saved data on restart
def restore_waiting_state():
    for key in user_memo:
        if key.startswith("used_"):
            continue
    # Nothing to restore for waiting_promo — it resets on restart

threading.Thread(target=run).start()

print("🚀 Bot Running...")
bot.infinity_polling()