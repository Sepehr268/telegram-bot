import random
import json
import os
from datetime import datetime, date
import pytz  # کتابخانه مدیریت منطقه زمانی
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# ==================== تنظیمات ====================
TOKEN = "8890382057:AAEsBVKIosV93lEfAULZWR-Osn6yLlA1lYA"
ADMIN_ID = 5247242492

DATA_FILE = "data.json"

# ==================== توابع کمکی زمان ====================
def get_iran_date():
    """محاسبه تاریخ امروز دقیقاً بر اساس ساعت رسمی ایران (تهران)"""
    iran_timezone = pytz.timezone('Asia/Tehran')
    iran_now = datetime.now(iran_timezone)
    return str(iran_now.date())

# ==================== مدیریت داده ====================
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"users": {}, "group_gifts": {}}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(data, chat_id, user_id, username, first_name):
    member_key = f"{chat_id}_{user_id}"
    
    if member_key not in data["users"]:
        data["users"][member_key] = {
            "chat_id": int(chat_id),
            "user_id": int(user_id),
            "username": username or first_name,
            "first_name": first_name,
            "size": 0,  # شروع از 0 سانت
            "last_increase_date": None,
            "last_casino_date": None
        }
    else:
        data["users"][member_key]["username"] = username or first_name
        data["users"][member_key]["first_name"] = first_name
        data["users"][member_key]["chat_id"] = int(chat_id)
        if "last_casino_date" not in data["users"][member_key]:
            data["users"][member_key]["last_casino_date"] = None
            
    return data["users"][member_key]

async def dick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_chat or not update.message:
        return
        
    data = load_data()
    chat_id = update.effective_chat.id
    user = update.effective_user
    
    u = get_user(data, chat_id, user.id, user.username, user.first_name)
    today = get_iran_date()

    if u["last_increase_date"] == today:
        await update.message.reply_text(
            f"⏳ {u['first_name']} عزیز، امروز قبلاً تو این گروه استفاده کردی!\n"
            f"📏 اندازه فعلی‌ات در این گروه: {u['size']} سانت\n"
            f"بعد از ساعت ۱۲ شب (به وقت ایران) دوباره بیا! 😄"
        )
        return

    # === سیستم شانس جدید تنظیم‌شده ===
    chance = random.random()  # یک عدد اعشاری بین 0 تا 1

    if chance < 0.80:
        # 80 درصد شانس مثبت (بین 1 تا 20 سانت)
        change = random.randint(1, 20)
    elif chance < 0.90:
        # 10 درصد شانس بدون تغییر (بین 0.80 تا 0.90)
        change = 0
    else:
        # 10 درصد شانس منفی در حد کم (بین 0.90 تا 1.0)
        change = random.randint(-5, -1)

    u["size"] = u["size"] + change
    u["last_increase_date"] = today
    save_data(data)

    if change > 0:
        emoji = "📈"
        msg = f"🔥 خوش‌شانسی! {change}+ سانت اضافه شد"
    elif change < 0:
        emoji = "📉"
        msg = f"😢 شانس دورت زد! {abs(change)}- سانت کم شد"
    else:
        emoji = "😐"
        msg = "شانست ثابت موند، هیچی تغییر نکرد!"

    await update.message.reply_text(
        f"{emoji} {u['first_name']}!\n"
        f"{msg}\n"
        f"📏 اندازه فعلی تو این گروه: {u['size']} سانت"
    )

async def casino(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_chat or not update.message:
        return

    data = load_data()
    chat_id = update.effective_chat.id
    user = update.effective_user
    
    u = get_user(data, chat_id, user.id, user.username, user.first_name)
    today = get_iran_date()

    if u.get("last_casino_date") == today:
        await update.message.reply_text(
            f"🎰 {u['first_name']} عزیز، شما امروز شانس کازینوی خودت رو در این گروه امتحان کردی!\n"
            f"بعد از ساعت ۱۲ شب (به وقت ایران) دوباره بیا و شانس بزرگت رو امتحان کن! 🎰"
        )
        return

    try:
        msg = await context.bot.send_dice(chat_id=chat_id, emoji="🎰", reply_to_message_id=update.message.message_id)
        dice_value = msg.dice.value
    except Exception as e:
        await update.message.reply_text("❌ خطا! لطفاً مطمئن شوید ربات در گروه ادمین است تا بتواند کازینو را ارسال کند.")
        return

    u["last_casino_date"] = today
    
    if dice_value == 64:
        u["size"] += 150
        save_data(data)
        await update.message.reply_text(
            f"🎉🎉 جک‌پات!!!! 🎉🎉\n"
            f"🔥 باورنکردنیه {u['first_name']}! شما ۷۷۷ آوردید!\n"
            f"🎁 جایزه بزرگ: +150 سانت به سایز شما اضافه شد!\n"
            f"📏 اندازه جدید شما در این گروه: {u['size']} سانت"
        )
    else:
        save_data(data)
        await update.message.reply_text(
            f"❌ حیف شد {u['first_name']}! ۷۷۷ ردیف نشد.\n"
            f"بعد از ساعت ۱۲ شب دوباره شانس کلافت رو امتحان کن! 😉"
        )

async def dicktop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_chat or not update.message:
        return
        
    data = load_data()
    chat_id = update.effective_chat.id
    group_users = [u for u in data["users"].values() if int(u.get("chat_id", 0)) == int(chat_id)]

    if not group_users:
        await update.message.reply_text("هنوز کسی تو این گروه ثبت‌نام نکرده! 😅")
        return

    sorted_users = sorted(group_users, key=lambda x: x["size"], reverse=True)

    medals = ["🥇", "🥈", "🥉"]
    text = "🏆 جدول برترین‌های این گروه:\n\n"

    for i, u in enumerate(sorted_users[:10]):
        medal = medals[i] if i < 3 else f"{i+1}."
        text += f"{medal} {u['first_name']}: {u['size']} سانت\n"

    await update.message.reply_text(text)

async def dickall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_chat or not update.message:
        return
        
    data = load_data()
    chat_id = update.effective_chat.id
    group_users = [u for u in data["users"].values() if int(u.get("chat_id", 0)) == int(chat_id)]

    if not group_users:
        await update.message.reply_text("هنوز کسی تو این گروه ثبت‌نام نکرده! 😅")
        return

    sorted_users = sorted(group_users, key=lambda x: x["size"], reverse=True)

    text = "👥 همه شرکت‌کنندگان این گروه:\n\n"
    for i, u in enumerate(sorted_users, 1):
        text += f"{i}. {u['first_name']}: {u['size']} سانت\n"

    await update.message.reply_text(text)

async def dickgift(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_chat or not update.message:
        return
        
    data = load_data()
    chat_id = str(update.effective_chat.id)
    today = get_iran_date()

    if "group_gifts" not in data:
        data["group_gifts"] = {}
        
    group_gift_info = data["group_gifts"].get(chat_id, {})

    if group_gift_info.get("last_gift_date") == today:
        winner_name = group_gift_info.get("gift_winner_today", "نامشخص")
        await update.message.reply_text(
            f"🎁 هدیه امروز این گروه قبلاً داده شده!\n"
            f"🏆 برنده: {winner_name}\n"
            f"بعد از ساعت ۱۲ شب دوباره قرعه‌کشی می‌کنیم! 😊"
        )
        return

    group_users = [k for k, u in data["users"].items() if int(u.get("chat_id", 0)) == int(update.effective_chat.id)]
    
    if len(group_users) < 1:
        await update.message.reply_text("کسی تو این گروه برای قرعه‌کشی وجود نداره! ابتدا باید اعضا حداقل یک‌بار دستور /dick رو زده باشن. 😅")
        return

    winner_key = random.choice(group_users)
    winner = data["users"][winner_key]
    gift = random.randint(5, 30)
    winner["size"] += gift

    data["group_gifts"][chat_id] = {
        "last_gift_date": today,
        "gift_winner_today": winner["first_name"]
    }
    save_data(data)

    await update.message.reply_text(
        f"🎉 قرعه‌کشی هدیه روزانه گروه!\n\n"
        f"🏆 برنده: {winner['first_name']}\n"
        f"🎁 جایزه: +{gift} سانت\n"
        f"📏 اندازه جدید: {winner['size']} سانت\n\n"
        f"تبریک! 🎊"
    )

async def dickset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ فقط ادمین می‌تونه این دستور رو بزنه!")
        return

    if len(context.args) < 2:
        await update.message.reply_text("فرمت در گروه فعلی: /dickset [user_id] [مقدار]")
        return

    try:
        chat_id = update.effective_chat.id
        target_user_id = str(context.args[0])
        new_size = int(context.args[1])
        
        member_key = f"{chat_id}_{target_user_id}"
        data = load_data()

        if member_key not in data["users"]:
            await update.message.reply_text("❌ کاربر در این گروه پیدا نشد!")
            return

        data["users"][member_key]["size"] = new_size
        save_data(data)
        await update.message.reply_text(f"✅ اندازه کاربر در این گروه به {new_size} سانت تغییر کرد.")
    except:
        await update.message.reply_text("❌ خطا! فرمت: /dickset [user_id] [مقدار]")

async def dickreset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ فقط ادمین می‌تونه این دستور رو بزنه!")
        return

    data = load_data()
    chat_id = update.effective_chat.id
    
    count = 0
    for k, u in list(data["users"].items()):
        if int(u.get("chat_id", 0)) == int(chat_id):
            data["users"][k]["size"] = 0
            data["users"][k]["last_increase_date"] = None
            data["users"][k]["last_casino_date"] = None
            count += 1
            
    save_data(data)
    await update.message.reply_text(f"✅ اندازه‌ همه اعضای این گروه ({count} نفر) به 0 ریست شد!")

async def dickban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ فقط ادمین می‌تونه این دستور رو بزنه!")
        return

    if not context.args:
        await update.message.reply_text("فرمت: /dickban [user_id]")
        return

    data = load_data()
    chat_id = update.effective_chat.id
    target_user_id = str(context.args[0])
    member_key = f"{chat_id}_{target_user_id}"

    if member_key in data["users"]:
        name = data["users"][member_key]["first_name"]
        del data["users"][member_key]
        save_data(data)
        await update.message.reply_text(f"✅ {name} از بازی در این گروه حذف شد.")
    else:
        await update.message.reply_text("❌ کاربر در این گروه پیدا نشد!")

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("dick", dick))
    app.add_handler(CommandHandler("casino", casino))
    app.add_handler(CommandHandler("dicktop", dicktop))
    app.add_handler(CommandHandler("dickall", dickall))
    app.add_handler(CommandHandler("dickgift", dickgift))
    app.add_handler(CommandHandler("dickset", dickset))
    app.add_handler(CommandHandler("dickreset", dickreset))
    app.add_handler(CommandHandler("dickban", dickban))

    print("✅ بات در حال اجراست...")
    app.run_polling()

if __name__ == "__main__":
    main()