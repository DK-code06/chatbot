from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv
import os
from chatbot_api import get_bot_response

load_dotenv()

app = Flask(__name__)

# MongoDB connection
client = MongoClient(os.getenv("MONGO_URI"))
db = client["EventPartnerDB"]
chats = db["chat_history"]

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/get', methods=['POST'])
def chatbot_reply():
    user_msg = request.form['message']
    bot_reply = get_bot_response(user_msg)

    # Store chat in MongoDB
    try:
        chats.insert_one({"user": user_msg, "bot": bot_reply})
    except Exception as e:
        print("MongoDB error:", e)

    return jsonify({'response': bot_reply})

if __name__ == "__main__":
    app.run(debug=True)
