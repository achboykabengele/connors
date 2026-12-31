import os
import requests
from flask import Flask, request, jsonify
from google import genai

app = Flask(__name__)

VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "connors123")
PAGE_ACCESS_TOKEN = os.environ.get("PAGE_ACCESS_TOKEN", "")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")

client = genai.Client(api_key=GEMINI_KEY) if GEMINI_KEY else None

def ask_gemini(message):
    if not client:
        return "Je suis là, mais ma clé Gemini n'est pas configurée."
    try:
        res = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=f"Tu es Connors, assistant sympa qui répond court et simple en français. Question: {message}"
        )
        return res.text
    except Exception as e:
        print("Gemini error:", e)
        return "Désolé, j'ai eu un petit bug, réessaie."

def send_message(sender_id, text):
    url = "https://graph.facebook.com/v21.0/me/messages"
    payload = {"recipient": {"id": sender_id}, "message": {"text": text[:2000]}}
    params = {"access_token": PAGE_ACCESS_TOKEN}
    r = requests.post(url, json=payload, params=params)
    print("Send:", r.status_code, r.text)

@app.route("/", methods=["GET"])
def home():
    return "Connors est en ligne !"

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Token invalide", 403

    data = request.get_json(force=True, silent=True) or {}
    print("Webhook reçu:", data)
    try:
        for entry in data.get("entry", []):
            for event in entry.get("messaging", []):
                sender = event.get("sender", {}).get("id")
                msg = event.get("message", {})
                text = msg.get("text")
                if sender and text:
                    reply = ask_gemini(text)
                    send_message(sender, reply)
    except Exception as e:
        print("Webhook error:", e)
    return "OK", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
