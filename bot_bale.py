# bot_bale_polling.py
import json
import random
import time
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
import threading

app = Flask(__name__)
CORS(app)

# ===== تنظیمات بات بله =====
BOT_TOKEN = "1198610886:A7NNYE_ncjG66hM58uSf2I_wpTsQUvU962k"  # از @BotFather در بله بگیر

CHAT_IDS = [
    "84232410",  # آیدی عددی اول
    "1628722991"   # آیدی عددی دوم
]

BALE_API_URL = f"https://tapi.bale.ai/bot{BOT_TOKEN}"

# ===== پیام‌های خوش‌آمدگویی رندوم =====
WELCOME_MESSAGES = [
    """
🎮 **به Fiddle Shop خوش اومدی!**

🔥 **قدرتمندترین فروشگاه اسکین و تامنیل ماینکرافت**

✨ اینجا می‌تونی:
• 🎨 اسکین‌های اختصاصی سفارش بدی
• 📸 تامنیل‌های حرفه‌ای بگیری
• 🖼️ پروفایل‌های ماینکرافتی طراحی کنی
• 📦 پک‌های طلایی تهیه کنی

🚀 **چطور سفارش بدیم؟**
1️⃣ وارد سایت بشو
2️⃣ محصول مورد نظر رو انتخاب کن
3️⃣ فرم رو پر کن و رسید رو آپلود کن
4️⃣ سفارشت ثبت میشه!

🔗 **لینک فروشگاه:** [Fiddle Shop](https://fiddleshop.com)

💬 **پشتیبانی:** @FiddleSupport

⭐ **حالا برو و محصول مورد علاقت رو پیدا کن!**
""",
    """
🛍️ **به Fiddle Shop خوش آمدی!**

🎯 **فروشگاه تخصصی ماینکرافت**

✅ **چرا ما؟**
• طراحی اختصاصی و منحصر‌به‌فرد
• سرعت بالا در تحویل سفارش
• پشتیبانی ۲۴/۷
• قیمت‌های باورنکردنی

📝 **برای سفارش:**
1. به سایت برو
2. محصول رو انتخاب کن
3. اطلاعات رو وارد کن
4. لذت ببر!

🔗 **سایت ما:** [Fiddle Shop](https://fiddleshop.com)

🎮 **همین الان اولین سفارشت رو ثبت کن!**
""",
    """
⚡ **سلام! به Fiddle Shop خوش اومدی!**

🎮 **فروشگاه تخصصی ماینکرافت برای گیمرهای حرفه‌ای**

✨ **محصولات ما:**
• 🎨 اسکین اختصاصی
• 📸 تامنیل یوتیوب
• 🖼️ پروفایل ماینکرافتی
• 📦 پک‌های ویژه

💳 **پرداخت آسان با کارت به شماره:** `6221061221867536`

🔗 **لینک فروشگاه:** [Fiddle Shop](https://fiddleshop.com)

🌟 **منتظر سفارش‌های خفنت هستیم!**
""",
    """
🔥 **خوش اومدی به Fiddle Shop!**

🎮 **بزرگترین فروشگاه طراحی ماینکرافت**

💎 **چه چیزهایی داریم؟**
• طراحی حرفه‌ای اسکین
• تامنیل‌های کلیک‌برانگیز
• پروفایل‌های لوکس
• پک‌های اقتصادی

📲 **برای سفارش کافیه به سایت بری و فرم رو پر کنی!**

🔗 **سایت:** [Fiddle Shop](https://fiddleshop.com)

🎯 **همین الان یه سفارش بده و استایل خودت رو بساز!**
"""
]

# ===== آخرین آپدیت دریافتی =====
last_update_id = 0

def send_message_to_chat(chat_id, message):
    """ارسال پیام به یک چت آیدی مشخص"""
    try:
        response = requests.post(
            f"{BALE_API_URL}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": message,
                "parse_mode": "Markdown",
                "disable_web_page_preview": True
            }
        )
        
        result = response.json()
        if result.get('ok'):
            print(f"✅ پیام به {chat_id} ارسال شد")
            return True
        else:
            print(f"❌ خطا در ارسال به {chat_id}: {result}")
            return False
    except Exception as e:
        print(f"❌ خطا در ارسال به {chat_id}: {e}")
        return False

def send_message_to_all_chats(message):
    """ارسال پیام به همه چت آیدی‌ها"""
    results = []
    for chat_id in CHAT_IDS:
        result = send_message_to_chat(chat_id, message)
        results.append(result)
    return any(results)

def send_welcome(chat_id):
    """ارسال پیام خوش‌آمدگویی رندوم به یک چت"""
    message = random.choice(WELCOME_MESSAGES)
    return send_message_to_chat(chat_id, message)

def send_order_to_bale(order_data):
    """سفارش رو به همه چت آیدی‌ها ارسال میکنه"""
    
    receipt_links = []
    card_numbers = []
    skin_links = []
    resource_links = []
    
    for item in order_data.get('items', []):
        if item.get('receiptLink'):
            receipt_links.append(item.get('receiptLink'))
        if item.get('cardNumber'):
            card_numbers.append(item.get('cardNumber'))
        if item.get('skinLink'):
            skin_links.append(item.get('skinLink'))
        if item.get('resourceLink'):
            resource_links.append(item.get('resourceLink'))
    
    receipt_links = list(set(receipt_links))
    card_numbers = list(set(card_numbers))
    skin_links = list(set(skin_links))
    resource_links = list(set(resource_links))
    
    message = f"""
🛍️ **سفارش جدید در Fiddle Shop**
─────────────────
📋 **شماره سفارش:** `{order_data.get('id', 'نامشخص')}`
📅 **تاریخ:** {order_data.get('date', 'نامشخص')}
🕐 **ساعت:** {order_data.get('time', 'نامشخص')}
👤 **کاربر:** {order_data.get('username', 'کاربر مهمان')}
💰 **مبلغ کل:** {order_data.get('total', 0):,} تومان

📦 **جزئیات سفارش:**
─────────────────
"""
    
    items = order_data.get('items', [])
    for i, item in enumerate(items, 1):
        message += f"\n{i}. **{item.get('name', 'نامشخص')}**"
        message += f"\n   💵 {item.get('price', 0):,} تومان"
        
        if item.get('details'):
            message += f"\n   📝 {item.get('details')}"
    
    if skin_links:
        message += f"\n\n🖼️ **لینک‌های اسکین:**"
        for link in skin_links:
            message += f"\n   • [مشاهده اسکین]({link})"
    
    if resource_links:
        message += f"\n\n📦 **لینک‌های ریسورس پک:**"
        for link in resource_links:
            message += f"\n   • [مشاهده ریسورس پک]({link})"
    
    if card_numbers:
        message += f"\n\n💳 **شماره کارت واریز:**"
        for card in card_numbers:
            message += f"\n   • `{card}`"
    
    if receipt_links:
        message += f"\n\n🧾 **لینک‌های رسید پرداخت:**"
        for link in receipt_links:
            message += f"\n   • [مشاهده رسید]({link})"
    
    message += f"\n\n─────────────────"
    message += f"\n🔗 **مشاهده در پنل ادمین:** [کلیک کنید](https://fiddleshop.com/admin.html)"
    
    return send_message_to_all_chats(message)

def check_updates():
    """بررسی آپدیت‌های جدید از بات (Polling)"""
    global last_update_id
    
    try:
        params = {"offset": last_update_id + 1, "timeout": 30}
        response = requests.get(f"{BALE_API_URL}/getUpdates", params=params)
        result = response.json()
        
        if result.get('ok'):
            updates = result.get('result', [])
            for update in updates:
                last_update_id = update.get('update_id', last_update_id)
                
                if 'message' in update:
                    message = update['message']
                    if 'text' in message:
                        text = message['text']
                        chat_id = message['chat']['id']
                        
                        if text == '/start':
                            print(f"📩 دریافت /start از {chat_id}")
                            send_welcome(chat_id)
        else:
            print(f"❌ خطا در getUpdates: {result}")
            
    except Exception as e:
        print(f"❌ خطا در check_updates: {e}")

def run_polling():
    """اجرای حلقه Polling"""
    print("🔄 شروع Polling...")
    while True:
        try:
            check_updates()
            time.sleep(1)
        except Exception as e:
            print(f"❌ خطا در حلقه Polling: {e}")
            time.sleep(5)

@app.route('/api/order', methods=['POST'])
def receive_order():
    try:
        order_data = request.json
        print(f"📦 سفارش جدید دریافت شد: {order_data.get('id')}")
        
        success = send_order_to_bale(order_data)
        
        if success:
            return jsonify({
                'status': 'success',
                'message': 'سفارش با موفقیت ثبت و به بله ارسال شد'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'خطا در ارسال به بله'
            }), 500
            
    except Exception as e:
        print(f"❌ خطا: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/test', methods=['GET'])
def test():
    return jsonify({
        'status': 'ok',
        'message': 'بات بله Fiddle Shop فعال است!',
        'chats': CHAT_IDS
    })

if __name__ == '__main__':
    print("🚀 بات بله Fiddle Shop در حال اجرا...")
    print(f"🤖 توکن: {BOT_TOKEN[:10]}...")
    print(f"📨 تعداد چت آیدی‌ها: {len(CHAT_IDS)}")
    for i, chat_id in enumerate(CHAT_IDS, 1):
        print(f"   {i}. {chat_id}")
    
    # راه‌اندازی Polling در یک ترد جداگانه
    polling_thread = threading.Thread(target=run_polling, daemon=True)
    polling_thread.start()
    
    print("🌐 وب‌سرویس روی پورت 5000 اجرا میشود")
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)