import requests
import json
import time

# ==============================
# CONFIG
# ==============================
BOT_TOKEN = "8712118205:AAHLN2u395qcj84n1C--6xoH3fWxlELUpM4"
API_URL = "https://king-bronx-op.vercel.app/api/key-bronx/number"

BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/"

COOLDOWN = 60

# Store users
user_last_request = {}
subscribed_users = set()   # Paid users

# ==============================
# FUNCTIONS
# ==============================

def get_updates(offset=None):
    url = BASE_URL + "getUpdates"
    params = {"timeout": 30, "offset": offset}
    return requests.get(url, params=params).json()

def send_message(chat_id, text):
    url = BASE_URL + "sendMessage"
    requests.post(url, data={"chat_id": chat_id, "text": text})

def send_photo(chat_id, photo_url, caption=""):
    url = BASE_URL + "sendPhoto"
    data = {
        "chat_id": chat_id,
        "photo": photo_url,
        "caption": caption
    }
    requests.post(url, data=data)

def number_lookup(number):
    params = {"key": "demotg", "num": number}
    try:
        return requests.get(API_URL, params=params).json()
    except:
        return {"error": "API Error"}

# ==============================
# MAIN
# ==============================

def main():
    update_id = None
    print("🤖 Bot Started...")

    while True:
        data = get_updates(update_id)

        if "result" in data:
            for item in data["result"]:
                update_id = item["update_id"] + 1

                if "message" in item:
                    msg = item["message"]
                    chat_id = msg["chat"]["id"]
                    text = msg.get("text", "")

                    current_time = time.time()

                    # START
                    if text == "/start":
                        send_message(chat_id,
                        "👋 Welcome!\n\n"
                        "Send number to check\n\n"
                        "💰 Use /plans to see subscription")

                    # PLANS
                    elif text == "/plans":
                        send_message(chat_id,
                        "💎 Subscription Plans:\n\n"
                        "⏱ 1 Hour = ₹10\n"
                        "📅 1 Day = ₹29\n"
                        "📆 1 Month = ₹200\n\n"
                        "🔥 Paid users get NO LIMIT")

                    # BUY (QR SEND)
                    elif text == "/buy":
                        send_photo(
                            chat_id,
                            "https://i.ibb.co/yourqr.png",  # 👈 yaha apni QR image ka link daal
                            caption=(
                                "💳 Pay using UPI\n\n"
                                "UPI ID: 8866007647-1@nyes\n\n"
                                "After payment send screenshot to admin\n"
                                "Then use /verify"
                            )
                        )

                    # VERIFY (Manual)
                    elif text == "/verify":
                        send_message(chat_id,
                        "📩 Send payment screenshot to admin\n"
                        "Admin will activate your subscription")

                    # ADMIN COMMAND (tum use karoge)
                    elif text.startswith("/approve"):
                        # Example: /approve 123456789
                        try:
                            user_id = int(text.split()[1])
                            subscribed_users.add(user_id)
                            send_message(chat_id, f"✅ User {user_id} approved")
                        except:
                            send_message(chat_id, "❌ Format: /approve USER_ID")

                    # NUMBER CHECK
                    elif text.isdigit():

                        # Check subscription
                        if chat_id not in subscribed_users:
                            last = user_last_request.get(chat_id, 0)
                            remaining = COOLDOWN - (current_time - last)

                            if remaining > 0:
                                send_message(chat_id,
                                f"⏳ Wait {int(remaining)} sec\n\n"
                                "💎 Buy subscription for unlimited access")
                                continue

                            user_last_request[chat_id] = current_time

                        send_message(chat_id, "🔍 Checking...")

                        result = number_lookup(text)
                        formatted = json.dumps(result, indent=2)

                        send_message(chat_id, f"📱 Result:\n{formatted}")

                    else:
                        send_message(chat_id, "❌ Invalid input")

        time.sleep(1)

# RUN
if __name__ == "__main__":
    main()