import os
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
MONGO_URI = os.getenv("MONGO_URI")

# MongoDB client
client = MongoClient(MONGO_URI)
db = client["EventPartnerDB"]
chats_collection = db["chat_history"]

def get_chat_history(last_n=5):
    """
    Fetch last n chat messages from MongoDB to provide context.
    """
    history = chats_collection.find().sort("_id", -1).limit(last_n)
    formatted = []
    for chat in reversed(list(history)):
        formatted.append({"role": "user", "content": chat["user"]})
        formatted.append({"role": "assistant", "content": chat["bot"]})
    return formatted

def get_bot_response(message):
    # Get previous context
    chat_history = get_chat_history(last_n=5)
    
    # Add the current user message
    chat_history.append({"role": "user", "content": message})

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "mistralai/mistral-7b-instruct",
        "messages": [
            {"role": "system", "content": "You are My Event Partner — a friendly assistant for weddings, birthdays, and corporate events."}
        ] + chat_history
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        data = response.json()
        if "choices" in data and len(data["choices"]) > 0:
            return data["choices"][0]["message"].get("content", "I couldn't generate a reply.")
        print("OpenRouter returned:", data)
        return "Sorry, I couldn't generate a reply 😅"
    except Exception as e:
        print("Error:", e)
        return "Something went wrong 😅"
