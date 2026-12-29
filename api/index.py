import random
import re
from flask import Flask, request, jsonify

app = Flask(__name__)

# --- 1. HANGMAN LOGIC ---
WORD_BANK = ["python", "program", "developer", "science", "laptop"]
MAX_ATTEMPTS = 6

def display_word(word, guessed_set):
    return " ".join(letter if letter in guessed_set else "_" for letter in word)

@app.route("/api/hangman/start", methods=["POST"])
def hangman_start():
    secret_word = random.choice(WORD_BANK)
    return jsonify({
        "secret_word": secret_word,
        "guessed_letters": [],
        "incorrect_guesses": 0,
        "display": display_word(secret_word, set()),
        "status": "playing",
        "message": "Game started! Guess a letter."
    })

@app.route("/api/hangman/guess", methods=["POST"])
def hangman_guess():
    data = request.get_json() or {}
    secret_word = data.get("secret_word", "")
    guessed = set(data.get("guessed_letters", []))
    incorrect = data.get("incorrect_guesses", 0)
    guess = str(data.get("guess", "")).lower().strip()

    if len(guess) != 1 or not guess.isalpha():
        return jsonify({**data, "display": display_word(secret_word, guessed), "message": "Invalid input. Enter a single letter."})

    if guess in guessed:
        return jsonify({**data, "display": display_word(secret_word, guessed), "message": f"You already guessed '{guess}'."})

    guessed.add(guess)
    if guess in secret_word:
        msg = f"Good job! '{guess}' is in the word."
    else:
        msg = f"Oops! '{guess}' is not in the word."
        incorrect += 1

    current = display_word(secret_word, guessed)
    status = "playing"
    if "_" not in current:
        status = "won"
        msg = f"Congratulations! You guessed '{secret_word.upper()}'!"
    elif incorrect >= MAX_ATTEMPTS:
        status = "lost"
        msg = f"Game Over! The word was '{secret_word.upper()}'."

    return jsonify({
        "secret_word": secret_word,
        "guessed_letters": sorted(list(guessed)),
        "incorrect_guesses": incorrect,
        "remaining": MAX_ATTEMPTS - incorrect,
        "display": current,
        "status": status,
        "message": msg
    })

# --- 2. CHATBOT LOGIC ---
def get_bot_response(user_input):
    user_input = user_input.lower().strip()
    if "hello" in user_input or "hi" in user_input:
        return "🤖 Bot: Hi! How can I help you today?"
    elif "how are you" in user_input:
        return "🤖 Bot: I'm fine, thanks! How are you doing?"
    elif "your name" in user_input:
        return "🤖 Bot: I am a simple rule-based Python chatbot."
    elif "bye" in user_input or "exit" in user_input:
        return "🤖 Bot: Goodbye! Have a great day!"
    else:
        return "🤖 Bot: I'm sorry, I don't understand that. Try 'hello', 'how are you', or 'bye'."

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    message = str(data.get("message", ""))
    if not message.strip():
        return jsonify({"reply": ""})
    return jsonify({"reply": get_bot_response(message)})

# --- 3. EMAIL EXTRACTOR LOGIC ---
@app.route("/api/extract-emails", methods=["POST"])
def extract_emails():
    data = request.get_json() or {}
    content = str(data.get("text", ""))
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    found = re.findall(email_pattern, content)
    unique_emails = sorted(set(found))
    return jsonify({
        "count": len(unique_emails),
        "emails": unique_emails
    })