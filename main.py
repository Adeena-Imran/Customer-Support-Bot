import os
import requests
from dotenv import load_dotenv


load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
gemini_url = "https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent"


orders = {
    "order123": "Shipped - Expected delivery in 3 days.",
    "order456": "Processing - Will ship in 2 days.",
    "order789": "Delivered - Package received yesterday."
}


faqs = {
    "return policy": "You can return any item within 30 days of delivery.",
    "shipping time": "Standard shipping takes 3-5 business days.",
    "warranty": "All our products come with a 1-year warranty."
}

offensive_keywords = ["idiot", "stupid", "dumb", "illiterate", "hate", "worst"]
escalation_keywords = ["angry", "cancel", "refund", "not working", "complaint", "speak to"]


def check_offensive_language(user_input):
    return any(word in user_input.lower() for word in offensive_keywords)


def needs_handoff(user_input):
    return any(word in user_input.lower() for word in escalation_keywords)


def get_order_status(order_id):
    return orders.get(order_id, f"Sorry! We couldn't find any order with ID '{order_id}'.")


def detect_faq(user_input):
    for keyword, answer in faqs.items():
        if keyword in user_input.lower():
            return answer
    return None


def call_gemini(prompt):
    headers = {
        "Content-Type": "application/json"
    }
    params = {
        "key": api_key
    }
    body = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }

    response = requests.post(gemini_url, headers=headers, params=params, json=body)
    response.raise_for_status()

    try:
        return response.json()['candidates'][0]['content']['parts'][0]['text']
    except (KeyError, IndexError):
        return "Sorry, I couldn't understand the response."

def human_agent_chat():
    print("👩‍💼 Human Agent: Hello! I'm here to assist you further.")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("👩‍💼 Human Agent: Thank you for reaching out. Goodbye!")
            break
        else:
            print("👩‍💼 Human Agent: I understand. We'll take care of it.")


def main():
    print("🤖 Welcome to Gemini Support Bot!")
    user_input = input("How can I help you today? ").strip()

    
    if check_offensive_language(user_input):
        print("⚠️ Please use respectful language. Transferring you to a human agent...")
        print("Human Agent: Hello! I'm here to assist you further.")
        return

    
    if needs_handoff(user_input):
        print("🔁 Your query seems complex. Transferring you to a human agent...")
        print("Human Agent: Hi! Let me help you with that.")
        human_agent_chat()
        return


    faq_answer = detect_faq(user_input)
    if faq_answer:
        print(f"📦 FAQ Answer: {faq_answer}")
        return

    
    if "order" in user_input.lower():
        order_id = None
        words = user_input.split()
        for word in words:
            if word.lower().startswith("order"):
                order_id = word.lower()
                break
        if order_id:
            print(f"📦 Order Status: {get_order_status(order_id)}")
        else:
            print(" Please provide a valid order ID (e.g., order123).")
        return

    
    print("💬 Let me think...")
    response = call_gemini(user_input)
    print("🤖 Gemini says:", response)


if __name__ == "__main__":
    main()
