#!/usr/bin/env python3
"""Twelve Questions Game - AI guesses your object using yes/no questions"""

import requests
import re

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"

FALLBACK_QUESTIONS = [
    "Is it bigger than a breadbox?", "Is it used daily?", "Is it electronic?",
    "Is it found in nature?", "Can it fit in a pocket?", "Is it made of metal?",
    "Is it edible?", "Is it expensive?", "Is it colorful?"
]


class GameState:
    def __init__(self):
        self.questions_asked = 0
        self.max_questions = 12
        self.qa_history = []
        self.games_played = 0
        self.games_won = 0

    def add_qa(self, question, answer):
        self.qa_history.append((question, answer))
        self.questions_asked += 1

    def reset_game(self):
        self.questions_asked = 0
        self.qa_history = []

    def questions_remaining(self):
        return self.max_questions - self.questions_asked

    def get_previous_questions(self):
        return [q.lower() for q, _ in self.qa_history]

    def record_result(self, won):
        self.games_played += 1
        if won:
            self.games_won += 1


def call_ai(prompt):
    """Send prompt to AI and return response"""
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False
        })
        if response.status_code == 200:
            return response.json()["message"]["content"].strip()
    except Exception as e:
        print(f"Error: {e}")
    return None


def clean_question(text):
    """Clean and format a question"""
    text = re.sub(r'^(Question:|Q:|\d+[\.\)])\s*', '', text, flags=re.IGNORECASE).strip()
    return text + ('?' if not text.endswith('?') else '')


def clean_guess(text):
    """Clean a guess response"""
    for phrase in ["I think it's", "It's", "I think", "My guess is", "The object is"]:
        text = text.replace(phrase, "")
    text = re.sub(r'^(a|an)\s+', '', text.strip(), flags=re.IGNORECASE)
    return text.rstrip('.!?').strip('"\'') or "physical object"


def build_question_prompt(game_state):
    """Build prompt for asking a question"""
    prompt = "You are guessing an object using yes/no questions.\n\n"

    if game_state.qa_history:
        prompt += "What you know:\n"
        for i, (q, a) in enumerate(game_state.qa_history, 1):
            prompt += f"Q{i}: {q} → {a}\n"
        prompt += "\n"

    prompt += f"Questions left: {game_state.questions_remaining()}\n\n"

    if game_state.questions_asked == 0:
        prompt += "Ask a broad yes/no question (e.g., 'Is it living?', 'Is it man-made?').\n"
    elif game_state.questions_remaining() <= 3:
        prompt += "Almost out of questions! Ask a specific yes/no question.\n"
    else:
        prompt += "Ask a strategic yes/no question to narrow it down.\n"

    prompt += "\nWrite ONLY the question - no numbers or prefixes.\nExamples: 'Is it alive?', 'Is it found indoors?'\n\nQuestion:"
    return prompt


def ask_question(game_state):
    """Generate next question from AI"""
    prompt = build_question_prompt(game_state)
    previous = game_state.get_previous_questions()

    for attempt in range(3):
        question = call_ai(prompt)
        if not question or len(question) < 5:
            continue

        question = clean_question(question)

        # Check for duplicates
        if question.lower() in previous:
            prompt += f"\n\nDo NOT ask '{question}' again. Ask something DIFFERENT."
            continue

        return question

    # Fallback to unused question
    for fallback in FALLBACK_QUESTIONS:
        if fallback.lower() not in previous:
            return fallback
    return "Is it physical?"


def make_guess(game_state):
    """AI makes final guess"""
    prompt = "Based on these yes/no answers, what is the ONE specific object?\n\n"
    for i, (q, a) in enumerate(game_state.qa_history, 1):
        prompt += f"{i}. {q} → {a}\n"
    prompt += "\nYou must output ONLY ONE object name. Do NOT make a list. Do NOT number your answer."
    prompt += "\nJust write the single object name (1-3 words maximum)."
    prompt += "\n\nExamples of correct answers:"
    prompt += "\ncar"
    prompt += "\ncoffee mug"
    prompt += "\nsmartphone"
    prompt += "\ngolden retriever"
    prompt += "\n\nWhat single object is it?"

    guess = call_ai(prompt)
    if not guess:
        return "unknown object"

    # If AI still outputs a list, take only the first line
    guess = guess.split('\n')[0]
    # Remove any leading numbers like "1." or "1)"
    guess = re.sub(r'^\d+[\.\)]\s*', '', guess)

    return clean_guess(guess)


def get_yes_no(prompt):
    """Get validated yes/no input"""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ['yes', 'y']:
            return 'yes'
        elif answer in ['no', 'n']:
            return 'no'
        elif answer == 'quit':
            return 'quit'
        print("Please answer 'yes' or 'no' (or 'quit')")


def show_stats(game_state):
    """Display game statistics"""
    print(f"\n{'='*50}\nGAME STATISTICS\n{'='*50}")
    print(f"🎮 Games played: {game_state.games_played}")
    print(f"🏆 Games won: {game_state.games_won}")
    if game_state.games_played > 0:
        win_rate = (game_state.games_won / game_state.games_played) * 100
        print(f"📊 Win rate: {win_rate:.1f}%")
    print(f"{'='*50}\n")


def show_knowledge(game_state):
    """Show current knowledge"""
    if not game_state.qa_history:
        print("\n[No questions asked yet]\n")
        return

    print(f"\n{'='*50}\nWHAT I KNOW\n{'='*50}")
    for q, a in game_state.qa_history:
        symbol = "✓" if a == "yes" else "✗"
        print(f"  {symbol} {q}")
    print(f"{'='*50}\n")


def play_round(game_state):
    """Play one round of the game"""
    game_state.reset_game()

    print(f"\n{'='*50}\n🎮 NEW GAME - TWELVE QUESTIONS 🎮\n{'='*50}")
    print("\nThink of any object. I'll ask up to 12 yes/no questions to guess it!")
    print(f"{'='*50}\n")

    if input("Ready? (yes/no): ").strip().lower() not in ['yes', 'y']:
        return True

    # Question loop
    while game_state.questions_remaining() > 0:
        print(f"\n{'='*50}")
        print(f"Question {game_state.questions_asked + 1}/12 (🎯 {game_state.questions_remaining()} left)")
        print(f"{'='*50}\n")

        question = ask_question(game_state)
        if not question:
            print("Error: Could not generate question!")
            return False

        print(f"🤖 AI: {question}")
        answer = get_yes_no("\nYour answer (yes/no): ")

        if answer == 'quit':
            return False

        game_state.add_qa(question, answer)

        # Early guess option after 10 questions
        if game_state.questions_asked >= 10 and game_state.questions_remaining() > 0:
            print("\n💭 I think I know...")
            if get_yes_no("Should I guess now? (yes/no): ") == 'yes':
                break

    # Make final guess
    print(f"\n{'='*50}\n🎯 TIME TO GUESS!\n{'='*50}")
    show_knowledge(game_state)

    print("\n🤔 Thinking...")
    guess = make_guess(game_state)
    print(f"\n🎯 My guess: {guess}\n{'='*50}")

    correct = get_yes_no("\nAm I correct? (yes/no): ")
    if correct == 'quit':
        return False

    if correct == 'yes':
        print("\n🎉 YES! I guessed it! 🎉")
        game_state.record_result(True)
    else:
        actual = input("\nWhat was it? ").strip()
        print(f"\nAh, {actual}! Good one!")
        game_state.record_result(False)

    return get_yes_no("\n🎮 Play again? (yes/no): ") == 'yes'


def check_ollama():
    """Check if Ollama is running"""
    try:
        response = requests.get("http://localhost:11434/api/tags")
        return response.status_code == 200
    except:
        return False


def main():
    """Main game loop"""
    print(f"{'='*50}\n🎮 TWELVE QUESTIONS GAME 🎮\n{'='*50}")
    print("\nI'll guess your object using 12 yes/no questions!")
    print("\nCommands: 'yes'/'no' to answer, 'stats' for statistics, 'quit' to exit")
    print(f"{'='*50}\n")

    if not check_ollama():
        print("⚠️  Ollama is not running!")
        print("Start it with: 'ollama serve'")
        print("Install model: 'ollama pull llama3.2:1b'")
        return

    game_state = GameState()

    while True:
        choice = input("Ready to play? (yes/stats/quit): ").strip().lower()

        if choice in ['quit', 'q']:
            print("\n👋 Thanks for playing!")
            break
        elif choice == 'stats':
            show_stats(game_state)
        elif choice in ['yes', 'y', '']:
            if not play_round(game_state):
                print("\n👋 Thanks for playing!")
                break
        else:
            print("Type 'yes', 'stats', or 'quit'")


if __name__ == "__main__":
    main()
