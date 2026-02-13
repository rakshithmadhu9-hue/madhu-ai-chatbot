from flask import Flask, render_template, request, jsonify
import json
import re
from datetime import datetime
from transformers import pipeline

app = Flask(__name__)

print("Loading AI model...")
chatbot_ai = pipeline("text-generation", model="distilgpt2")

MEMORY_FILE = "memory.json"


# --------- MEMORY ---------

def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        memory = {
            "name": "",
            "girlfriend": "",
            "age": "",
            "running_partner": "",
            "benchmates": "",
            "relationship_start_year": ""
        }
        with open(MEMORY_FILE, "w") as f:
            json.dump(memory, f)
        return memory


def save_memory():
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)


memory = load_memory()


# --------- REMEMBER INFO ---------

def remember_info(text):

    if "my name is" in text.lower():
        memory["name"] = text.split("my name is")[1].strip()
        save_memory()
        return "Got it! I saved your name."

    if "my girlfriend is" in text.lower():
        memory["girlfriend"] = text.split("my girlfriend is")[1].strip()
        save_memory()
        return "Got it! I saved your girlfriend."

    if "i am" in text.lower() and "years old" in text.lower():
        age = re.findall(r'\d+', text)
        if age:
            memory["age"] = age[0]
            save_memory()
            return "Got it! I saved your age."

    if "my running partner is" in text.lower():
        memory["running_partner"] = text.split("my running partner is")[1].strip()
        save_memory()
        return "Got it! I saved your running partner."

    if "my benchmates are" in text.lower():
        memory["benchmates"] = text.split("my benchmates are")[1].strip()
        save_memory()
        return "Got it! I saved your benchmates."

    if "my relationship started in" in text.lower():
        year = re.findall(r'\d{4}', text)
        if year:
            memory["relationship_start_year"] = year[0]
            save_memory()
            return "Got it! I saved your relationship start year."

    return None


# --------- ANSWER QUESTIONS ---------

def answer_questions(text):

    text = text.lower()

    if "what is my name" in text:
        return memory["name"] if memory["name"] else "Tell me your name first."

    if "how old am i" in text:
        return memory["age"] + " years old" if memory["age"] else "Tell me your age first."

    if "who is my girlfriend" in text:
        return memory["girlfriend"] if memory["girlfriend"] else "Tell me your girlfriend name first."

    if "running partner" in text:
        return memory["running_partner"] if memory["running_partner"] else "Tell me your running partner first."

    if "benchmates" in text:
        return memory["benchmates"] if memory["benchmates"] else "Tell me your benchmates first."

    if "how many years" in text and "relationship" in text:
        if memory["relationship_start_year"]:
            years = datetime.now().year - int(memory["relationship_start_year"])
            return f"You have been in relationship for {years} years."
        else:
            return "Tell me when your relationship started."

    return None


# --------- ROUTES ---------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json["message"]

    memory_response = remember_info(user_input)
    if memory_response:
        return jsonify({"reply": memory_response})

    question_response = answer_questions(user_input)
    if question_response:
        return jsonify({"reply": question_response})

    # AI fallback
    ai_reply = chatbot_ai(
        user_input,
        max_new_tokens=40,
        temperature=0.7,
        do_sample=True,
        pad_token_id=50256
    )

    response = ai_reply[0]["generated_text"].replace(user_input, "").strip()
    return jsonify({"reply": response})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

