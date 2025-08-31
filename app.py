from flask import Flask, render_template, request, jsonify, session
from textblob import TextBlob
import os
import random

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Mood keywords and emojis
MOOD_MAP = {
    "happy": ("Happy", "😊", ["Yay! Keep smiling 😄", "That's fantastic! Keep that positive energy!", "It's wonderful to hear you're feeling so great."]),
    "joy": ("Happy", "😊", ["I'm so glad to hear that! Keep spreading the joy!", "That sounds wonderful!", "Your happiness is contagious!"]),
    "sad": ("Sad", "😢", ["I'm here for you 💛", "It's okay to feel this way. Remember, tough times don't last.", "Please know that I'm here to listen."]),
    "sadness": ("Sad", "😢", ["I'm sorry to hear that. I'm here to support you.", "It's okay to not be okay.", "Let's take a moment and just breathe."]),
    "angry": ("Angry", "😡", ["Take a deep breath 😌", "Let's work through this together. What can we do?", "It's okay to be angry, just don't let it consume you."]),
    "excited": ("Excited", "🤩", ["Awesome! Keep that energy up 🚀", "That's amazing news! I'm excited for you!", "Your enthusiasm is contagious!"]),
    "exuberance": ("Excited", "🤩", ["I can feel your energy! That's incredible!", "What a great vibe! Keep it up!", "Your excitement is off the charts!"]),
    "calm": ("Neutral", "😐", ["It's good to feel calm. What's on your mind?", "A calm state is great for clear thinking.", "I'm here for you if you need to talk."]),
}

DEFAULT_MOOD = ("Neutral", "😐", "Hmm, tell me more...")

# Motivational quotes for each mood
MOOD_QUOTES = {
    "Happy": "Happiness is a direction, not a place. – Sydney J. Harris",
    "Sad": "Tough times never last, but tough people do. – Robert H. Schuller",
    "Angry": "For every minute you remain angry, you give up sixty seconds of peace. – Ralph Waldo Emerson",
    "Excited": "The future belongs to those who believe in the beauty of their dreams. – Eleanor Roosevelt",
    "Neutral": "Keep calm and carry on."
}

# Mood-specific flashcards
FLASHCARDS = {
    "Happy": [
        "Did you know? Positive mood boosts memory retention!",
        "Fact: Laughter is a great stress reliever and improves your mood.",
        "Tip: Share your happiness with others to make it last even longer!"
    ],
    "Sad": [
        "Tip: Take a short walk outside. Nature can have a calming effect.",
        "Remember: It's okay to ask for help. A friend or family member can offer support.",
        "Try writing down your feelings in a journal to process them."
    ],
    "Angry": [
        "Tip: Count to ten before you react. It gives you a moment to calm down.",
        "Exercise can be a healthy outlet for frustration.",
        "Practice deep breathing exercises to help manage intense emotions."
    ],
    "Excited": [
        "Awesome! Channel that energy into a productive task or a new hobby.",
        "Learning is better when you're excited and curious!",
        "Celebrate your feelings! Acknowledging them makes them more powerful."
    ],
    "Neutral": [
        "Neutral moods are great for focus and concentration.",
        "Tip: Use this time to learn something new or plan your day.",
        "Mindful meditation can help you stay present and centered."
    ]
}

# Word list for the guessing game
GAME_WORDS = ["python", "flask", "code", "mood", "chat", "vibe"]

@app.route("/")
def index():
    if 'chat_history' not in session:
        session['chat_history'] = []
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").lower()
    session['chat_history'].append({"role": "user", "message": user_message})

    # Game logic: Check if a game is already active
    if session.get('game_active'):
        secret_word = session.get('secret_word')
        guesses_left = session.get('guesses_left')
        
        # Clue request logic
        if user_message in ["clue", "hint"]:
            session['guesses_left'] = guesses_left - 1
            if session['guesses_left'] > 0:
                unrevealed_letters = [char for char in secret_word if char not in session.get('revealed_letters', [])]
                if unrevealed_letters:
                    clue_letter = random.choice(unrevealed_letters)
                    session['revealed_letters'].append(clue_letter)
                    reply = f"Let's see... a clue for you! The letter **{clue_letter.upper()}** is in the word. You have {session['guesses_left']} guesses left. Keep going!"
                else:
                    reply = f"I've given all the clues I can! You still have {session['guesses_left']} guesses left. You can do it!"
                mood = "Game"
            else:
                session.pop('game_active')
                reply = f"Oh no, game over! The word was '{secret_word}'. Don't worry, you can always try again! 😊"
                mood = "Sad"
            
            return jsonify({
                "mood": mood,
                "reply": reply,
                "flashcard": "Game Active",
                "quote": None
            })

        # Regular guess logic
        if user_message == secret_word:
            session.pop('game_active')
            reply = f"🎉 WOW, you got it! The word was '{secret_word}'. You're a natural! How about another round? 😉"
            mood = "Excited"
        else:
            session['guesses_left'] = guesses_left - 1
            if session['guesses_left'] > 0:
                hint_length = len(secret_word)
                reply = f"Hmm, that's not it. The word has {hint_length} letters, though! You've got {session['guesses_left']} guesses left. You can do this!"
                mood = "Game"
            else:
                session.pop('game_active')
                reply = f"Oh no, game over! The word was '{secret_word}'. Don't worry, you can always try again! 😊"
                mood = "Sad"
        
        return jsonify({
            "mood": mood,
            "reply": reply,
            "flashcard": "Game Active" if session.get('game_active') else "Game Over",
            "quote": None
        })

    # Check for game activation keywords before mood analysis
    if user_message in ["play", "game", "let's play", "yes"]:
        session['game_active'] = True
        session['secret_word'] = random.choice(GAME_WORDS)
        session['guesses_left'] = 5
        session['revealed_letters'] = []
        reply = "Awesome! Let's play a word guessing game! I'm thinking of a word. You have 5 tries to guess it. Good luck! Let's begin! 🎮"
        mood = "Excited"
        return jsonify({
            "mood": f"{mood} 🎮",
            "reply": reply,
            "flashcard": "Game Active",
            "quote": None
        })
    
    # Handle the 'no' response
    elif user_message in ["no", "nah", "not now", "nope"]:
        reply = "Okay, we'll play next time! Have a good day. 👋"
        mood = "Neutral"
        flashcard_text = "Thanks for checking in! 😊"
        return jsonify({
            "mood": f"{mood} 😐",
            "reply": reply,
            "flashcard": flashcard_text,
            "quote": MOOD_QUOTES.get(mood, "")
        })

    # Regular chat logic
    blob = TextBlob(user_message)
    polarity = blob.sentiment.polarity
    mood, emoji, replies = DEFAULT_MOOD
    
    for keyword, (kw_mood, kw_emoji, kw_replies) in MOOD_MAP.items():
        if keyword in user_message:
            mood, emoji, replies = kw_mood, kw_emoji, kw_replies
            break
    else: 
        if polarity > 0.5:
            mood, emoji, replies = MOOD_MAP.get("happy", DEFAULT_MOOD)
        elif polarity < -0.5:
            mood, emoji, replies = MOOD_MAP.get("sad", DEFAULT_MOOD)

    quote = MOOD_QUOTES.get(mood, "")
    flashcard_text = random.choice(FLASHCARDS.get(mood, FLASHCARDS["Neutral"]))
    reply = random.choice(replies)
    
    final_reply = reply + " Would you like to play a game? Just type 'play' to start!"
    
    return jsonify({
        "mood": f"{mood} {emoji}",
        "reply": final_reply,
        "flashcard": flashcard_text,
        "quote": quote,
    })

if __name__ == "__main__":
    app.run(debug=True)