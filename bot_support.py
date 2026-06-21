# bot_support.py
import json
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import time
import re

app = Flask(__name__)
CORS(app)

# ============================================
# ⚠️ تنظیمات - اینجا رو حتما تغییر بده!
# ============================================

BOT_TOKEN = "1119971759:86ZarUg8G2aAu5wN30UGZXGFmE6xgzh0fHw"

ADMIN_CHAT_IDS = [
    "84232410",
    
]

# ============================================

BALE_API_URL = f"https://tapi.bale.ai/bot{BOT_TOKEN}"

messages = []
last_update_id = 0
user_sessions = {}

QUICK_REPLIES = {
    '✅ تایید شد': '✅ سفارش شما تایید شد! به زودی شروع میکنیم.',
    '⏳ در حال بررسی': '⏳ سفارش شما در حال بررسی است. به زودی اطلاع می‌دیم.',
    '📤 ارسال شد': '📤 سفارش شما ارسال شد. لینک دانلود برای شما ارسال میشود.',
    '❌ لغو شد': '❌ سفارش شما لغو شد. در صورت نیاز مجدد ثبت کنید.',
    '📝 پاسخ دستی': '✏️ لطفاً پاسخ خود را با فرمت `/reply [متن]` ارسال کنید.'
}

def send_message_to_admin(chat_id, user_message, user_id, username="کاربر"):
    user_sessions[chat_id] = user_id
    
    message = f"""
💬 **پیام جدید از پشتیبانی سایت**

👤 **کاربر:** `{user_id}`
📛 **نام:** {username}
📝 **پیام:**
{user_message}

─────────────────
💡 **برای پاسخ، یکی از روش‌های زیر را انتخاب کنید:**

📌 **روش ۱ - کلیک روی دکمه‌های زیر:**
از دکمه‌های پایین صفحه استفاده کنید.

📌 **روش ۲ - پاسخ دستی:**
`/reply [متن پاسخ شما]`

📝 **مثال:** `/reply سلام! سفارش شما در حال بررسی است.`
"""
    
    try:
        response = requests.post(
            f"{BALE_API_URL}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": message,
                "parse_mode": "Markdown",
                "reply_markup": {
                    "keyboard": [
                        ["✅ تایید شد", "⏳ در حال بررسی"],
                        ["📤 ارسال شد", "❌ لغو شد"],
                        ["📝 پاسخ دستی"]
                    ],
                    "resize_keyboard": True,
                    "one_time_keyboard": False
                }
            },
            timeout=15
        )
        result = response.json()
        print(f"📤 ارسال به ادمین {chat_id}: {result.get('ok', False)}")
        return result.get('ok', False)
    except Exception as e:
        print(f"❌ خطا در ارسال به ادمین: {e}")
        return False

def send_message_to_user(user_id, reply_text):
    message = f"""
💬 **پاسخ پشتیبانی Fiddle Shop**

👋 سلام! پاسخ تیم پشتیبانی به پیام شما:

📝 {reply_text}

─────────────────
💡 **برای ادامه مکالمه، پیام جدید ارسال کنید.**
"""
    
    try:
        response = requests.post(
            f"{BALE_API_URL}/sendMessage",
            json={
                "chat_id": user_id,
                "text": message,
                "parse_mode": "Markdown"
            },
            timeout=15
        )
        result = response.json()
        print(f"📤 ارسال به کاربر {user_id}: {result.get('ok', False)}")
        if result.get('ok'):
            # ذخیره پاسخ در تاریخچه
            messages.append({
                'from': 'admin',
                'to': user_id,
                'message': reply_text,
                'time': time.strftime('%H:%M'),
                'date': time.strftime('%Y-%m-%d')
            })
        return result.get('ok', False)
    except Exception as e:
        print(f"❌ خطا در ارسال به کاربر: {e}")
        return False

def send_to_all_admins(user_message, user_id, username):
    results = []
    for chat_id in ADMIN_CHAT_IDS:
        result = send_message_to_admin(chat_id, user_message, user_id, username)
        results.append(result)
    return any(results)

def check_updates():
    global last_update_id, messages
    
    try:
        params = {"offset": last_update_id + 1, "timeout": 30}
        response = requests.get(f"{BALE_API_URL}/getUpdates", params=params, timeout=30)
        result = response.json()
        
        if result.get('ok'):
            updates = result.get('result', [])
            if updates:
                print(f"📩 دریافت {len(updates)} آپدیت جدید")
            
            for update in updates:
                last_update_id = update.get('update_id', last_update_id)
                
                if 'message' in update:
                    message = update['message']
                    chat_id = message['chat']['id']
                    
                    if 'text' in message:
                        text = message['text']
                        print(f"📩 پیام از {chat_id}: {text[:30]}...")
                        
                        # ===== پاسخ سریع =====
                        if text in QUICK_REPLIES:
                            reply_text = QUICK_REPLIES[text]
                            if chat_id in user_sessions:
                                user_id = user_sessions[chat_id]
                                print(f"📤 ارسال پاسخ سریع به {user_id}: {reply_text[:30]}...")
                                success = send_message_to_user(user_id, reply_text)
                                if success:
                                    requests.post(
                                        f"{BALE_API_URL}/sendMessage",
                                        json={
                                            "chat_id": chat_id,
                                            "text": f"✅ پاسخ شما به کاربر `{user_id}` ارسال شد!\n📝 {reply_text}",
                                            "parse_mode": "Markdown",
                                            "reply_markup": {"remove_keyboard": True}
                                        },
                                        timeout=15
                                    )
                        
                        # ===== پاسخ دستی =====
                        elif text.startswith('/reply'):
                            reply_text = text.replace('/reply', '').strip()
                            if reply_text and chat_id in user_sessions:
                                user_id = user_sessions[chat_id]
                                print(f"📤 ارسال پاسخ دستی به {user_id}: {reply_text[:30]}...")
                                success = send_message_to_user(user_id, reply_text)
                                if success:
                                    requests.post(
                                        f"{BALE_API_URL}/sendMessage",
                                        json={
                                            "chat_id": chat_id,
                                            "text": f"✅ پاسخ شما به کاربر `{user_id}` ارسال شد!\n📝 {reply_text}",
                                            "parse_mode": "Markdown"
                                        },
                                        timeout=15
                                    )
                        
                        # ===== /start =====
                        elif text == '/start':
                            welcome = """
🤖 **به بات پشتیبانی Fiddle Shop خوش اومدی!**

💬 **چطور کار میکنه؟**
1️⃣ کاربران از طریق سایت پیام می‌فرستند
2️⃣ پیام‌ها به اینجا میاد
3️⃣ شما با یکی از روش‌های زیر پاسخ می‌دید:

📌 **روش ۱ - کلیک روی دکمه‌ها:**
از دکمه‌های پایین صفحه استفاده کنید.

📌 **روش ۲ - پاسخ دستی:**
`/reply متن پاسخ شما`

📝 **مثال:**
`/reply سلام! سفارش شما آماده شده است.`

✅ **برای دریافت پیام‌های جدید، صبر کنید...**
"""
                            requests.post(
                                f"{BALE_API_URL}/sendMessage",
                                json={
                                    "chat_id": chat_id,
                                    "text": welcome,
                                    "parse_mode": "Markdown"
                                },
                                timeout=15
                            )
    except Exception as e:
        print(f"❌ خطا در check_updates: {e}")

def run_polling():
    print("🔄 شروع Polling بات پشتیبانی...")
    while True:
        try:
            check_updates()
            time.sleep(2)
        except Exception as e:
            print(f"❌ خطا در حلقه Polling: {e}")
            time.sleep(5)

# ===== API =====
@app.route('/api/support/send', methods=['POST'])
def send_support_message():
    try:
        data = request.json
        user_id = data.get('user_id')
        message = data.get('message')
        username = data.get('username', 'کاربر مهمان')
        
        print(f"📩 دریافت پیام از {username} ({user_id}): {message[:50]}...")
        
        if not user_id or not message:
            return jsonify({'status': 'error', 'message': 'اطلاعات ناقص'}), 400
        
        messages.append({
            'from': 'user',
            'to': 'admin',
            'user_id': user_id,
            'username': username,
            'message': message,
            'time': time.strftime('%H:%M'),
            'date': time.strftime('%Y-%m-%d')
        })
        
        success = send_to_all_admins(message, user_id, username)
        
        if success:
            return jsonify({
                'status': 'success',
                'message': 'پیام شما به پشتیبانی ارسال شد'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'خطا در ارسال پیام به ادمین'
            }), 500
            
    except Exception as e:
        print(f"❌ خطا: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/support/history', methods=['GET'])
def get_support_history():
    try:
        # فقط 100 پیام آخر
        history = messages[-100:] if len(messages) > 100 else messages
        return jsonify({
            'status': 'success',
            'messages': history
        }), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/support/test', methods=['GET'])
def test_support():
    return jsonify({
        'status': 'ok',
        'message': 'بات پشتیبانی Fiddle Shop فعال است!',
        'admins': ADMIN_CHAT_IDS,
        'messages_count': len(messages),
        'bot_token_ok': bool(BOT_TOKEN and BOT_TOKEN != 'توکن_بات_پشتیبانی_خودت_اینجا')
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🤖 بات پشتیبانی Fiddle Shop")
    print("=" * 60)
    
    if BOT_TOKEN == 'توکن_بات_پشتیبانی_خودت_اینجا':
        print("❌ ERROR: توکن بات را تنظیم کنید!")
        print("   BOT_TOKEN = 'توکن_خودت'")
        exit(1)
    
    if ADMIN_CHAT_IDS[0] == 'آیدی_چت_ادمین_اول_اینجا':
        print("❌ ERROR: آیدی چت ادمین را تنظیم کنید!")
        print("   ADMIN_CHAT_IDS = ['آیدی_خودت']")
        exit(1)
    
    print(f"🔑 توکن: {BOT_TOKEN[:10]}...")
    print(f"👥 ادمین‌ها: {ADMIN_CHAT_IDS}")
    
    try:
        test = requests.get(f"{BALE_API_URL}/getMe", timeout=10)
        if test.status_code == 200:
            print("✅ اتصال به بات بله برقرار است!")
        else:
            print(f"❌ خطا در اتصال به بات: {test.status_code}")
    except Exception as e:
        print(f"❌ خطا در اتصال به بات: {e}")
    
    print("=" * 60)
    print("🌐 وب‌سرویس روی پورت 5001 اجرا میشود")
    print("📌 تست: http://localhost:5001/api/support/test")
    print("=" * 60)
    
    threading.Thread(target=run_polling, daemon=True).start()
    app.run(host='0.0.0.0', port=5001, debug=False, use_reloader=False)