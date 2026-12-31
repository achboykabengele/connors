from flask import Flask, request, jsonify
import os
import requests
from google import genai

app = Flask(__name__)

# On met les clés dans Render, pas ici
GEMINI_KEY = os.environ.get("GEMINI_KEY")
PAGE_TOKEN = os.environ.get("PAGE_TOKEN")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "connors123")

client = genai.Client(api_key=GEMINI_KEY)

@app.route("/", methods=["GET"])
def home():
    return "Connors.2.0 est en ligne !"

# C'est l'adresse Webhook que Facebook va appeler
@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        # Facebook vérifie que c'est bien toi
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Erreur de verification", 403

    if request.method == "POST":
        data = request.get_json()
        try:
            for entry in data.get("entry", []):
                for event in entry.get("messaging", []):
                    sender_id = event["sender"]["id"]
                    if "message" in event and "text" in event["message"]:
                        question = event["message"]["text"]
                        # Connors réfléchit
                        reponse = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=f"Tu es un agent de boutique a Kinshasa. Reponds simplement et gentiment en francais. Client : {question}"
                        )
                        # Connors envoie la réponse sur Messenger
                        requests.post(
                            "https://graph.facebook.com/v21.0/me/messages",
                            params={"access_token": PAGE_TOKEN},
                            json={"recipient": {"id": sender_id}, "message": {"text": reponse.text}}
                        )
        except Exception as e:
            print("Erreur :", e)
        return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

