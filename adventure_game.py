#!/usr/bin/env python3
"""
Choose Your Own Adventure Game with AI
The AI narrates an interactive story where you make choices to determine the outcome.
"""

import requests
import json

# ============================================
# CONFIGURATION
# ============================================
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"
MAX_ITERATIONS = 5


# ============================================
# GAME STATE MANAGEMENT
# ============================================
class AdventureState:
    """Manages the state of the adventure game"""

    def __init__(self):
        self.iteration = 0
        self.max_iterations = MAX_ITERATIONS
        self.story_history = []  # List of (segment, choice) tuples
        self.games_played = 0

    def add_story_segment(self, segment, choice=None):
        """Add a story segment and the choice made"""
        self.story_history.append({
            'iteration': self.iteration,
            'segment': segment,
            'choice': choice
        })

    def increment_iteration(self):
        """Move to next iteration"""
        self.iteration += 1

    def is_final_iteration(self):
        """Check if we're at or past the final iteration"""
        return self.iteration >= self.max_iterations - 1

    def iterations_remaining(self):
        """Get number of iterations left"""
        return self.max_iterations - self.iteration

    def reset(self):
        """Reset for a new game"""
        self.iteration = 0
        self.story_history = []
        self.games_played += 1

    def get_story_context(self):
        """Build context string from story history"""
        context = ""
        for entry in self.story_history:
            context += f"\n[Turn {entry['iteration']}]\n{entry['segment']}\n"
            if entry['choice']:
                context += f"Player chose: {entry['choice']}\n"
        return context


# ============================================
# AI INTERACTION
# ============================================
def call_ai(messages):
    """
    Send messages to the AI and get a response.

    messages: List of message dictionaries with 'role' and 'content'
    Returns: AI response text or None on error
    """
    try:
        payload = {
            "model": MODEL_NAME,
            "messages": messages,
            "stream": False
        }

        response = requests.post(OLLAMA_URL, json=payload)

        if response.status_code == 200:
            result = response.json()
            return result["message"]["content"].strip()
        else:
            print(f"Error: AI returned status code {response.status_code}")
            return None

    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to Ollama. Is it running?")
        return None
    except Exception as e:
        print(f"Error: {str(e)}")
        return None


# ============================================
# STORY GENERATION
# ============================================
def build_system_prompt(game_state):
    """Build the system prompt that defines the AI's role"""
    prompt = f"""You are a creative adventure game narrator. Your role is to:

1. Tell an engaging, exciting story with vivid descriptions
2. Present EXACTLY TWO choices at the end of each story segment
3. Build the story toward an epic conclusion
4. Keep each story segment focused and concise (2-4 paragraphs)

IMPORTANT RULES:
- Always number the choices as "1." and "2."
- Make choices meaningful and different from each other
- Increase the stakes and drama as the story progresses
- The story MUST conclude with an epic ending by turn {game_state.max_iterations}
- Do NOT ask questions - just present the story and choices
- Keep the tone exciting and immersive
- NEVER write "Player chose" or similar text in your output
- DO NOT mention what choice the player made - just continue the story
- Only narrate what happens, not what was chosen

Format your response EXACTLY like this:
[Story segment text here with vivid descriptions]

What do you do?
1. [First choice description]
2. [Second choice description]"""

    return prompt


def build_story_prompt(game_state, is_start=False):
    """Build the prompt for generating the next story segment"""

    if is_start:
        # Starting prompt
        prompt = f"""Begin an exciting adventure story. This is turn 1 of {game_state.max_iterations}.

Create a compelling opening that:
- Sets the scene with vivid details
- Introduces an interesting situation or challenge
- Ends with TWO distinct choices for what to do next

Remember: Number the choices as "1." and "2." """

    elif game_state.is_final_iteration():
        # Final iteration - must conclude
        context = game_state.get_story_context()

        # Get the last choice made
        last_choice = None
        if game_state.story_history:
            last_entry = game_state.story_history[-1]
            if last_entry.get('choice'):
                last_choice = last_entry['choice']

        prompt = f"""This is turn {game_state.iteration + 1} of {game_state.max_iterations} - the FINAL TURN.

CONTEXT (for your reference only - DO NOT copy this format):
{context}

IMPORTANT - THE PLAYER'S LAST CHOICE:
The player selected: {last_choice if last_choice else 'N/A'}

YOUR TASK - Create the EPIC CONCLUSION:
- Resolve the main conflict dramatically based on the player's choice
- Provide a satisfying, exciting ending
- Make it feel like a grand finale
- DO NOT present choices - just tell the epic conclusion
- DO NOT write "Player chose" or mention choice numbers
- Just narrate the thrilling finale

Write the final chapter of this adventure now!"""

    else:
        # Middle iteration
        context = game_state.get_story_context()
        remaining = game_state.iterations_remaining()

        # Get the last choice made
        last_choice = None
        if game_state.story_history:
            last_entry = game_state.story_history[-1]
            if last_entry.get('choice'):
                last_choice = last_entry['choice']

        prompt = f"""This is turn {game_state.iteration + 1} of {game_state.max_iterations}. ({remaining} turns until the finale)

CONTEXT (for your reference only - DO NOT copy this format):
{context}

IMPORTANT - THE PLAYER'S LAST CHOICE:
The player selected: {last_choice if last_choice else 'N/A'}
You MUST continue the story based on this choice.

YOUR TASK - Generate the next story segment:
- Continue naturally from where the story left off
- Build on what happened BASED ON THE PLAYER'S CHOICE ABOVE
- Increase the tension and stakes
- Present TWO new choices (numbered "1." and "2.")
- Move the story toward an exciting climax
- DO NOT write "Player chose" or mention the choice number in your narrative
- Just tell what happens next in the story"""

    return prompt


def generate_story_segment(game_state, is_start=False):
    """Generate the next story segment with choices"""

    messages = [
        {"role": "system", "content": build_system_prompt(game_state)},
        {"role": "user", "content": build_story_prompt(game_state, is_start)}
    ]

    print("\n🤔 The narrator is crafting the story...\n")
    response = call_ai(messages)

    # Remove the phrase "Player chose: Choice X" from the response
    if response:
        import re
        # Remove patterns like "Player chose: Choice 1" or "Player chose Choice 1"
        response = re.sub(r'Player chose:?\s*Choice\s*\d+', '', response, flags=re.IGNORECASE)
        # Also remove just "Player chose:" in case it appears alone
        response = re.sub(r'Player chose:?', '', response, flags=re.IGNORECASE)

    return response


# ============================================
# INPUT VALIDATION
# ============================================
def get_choice():
    """Get and validate user's choice (1 or 2)"""
    while True:
        user_input = input("\nYour choice (1 or 2, or 'quit' to exit): ").strip().lower()

        if user_input in ['quit', 'q', 'exit']:
            return 'quit'

        if user_input in ['1', '2']:
            return int(user_input)

        print("❌ Invalid choice! Please enter 1 or 2.")


# ============================================
# GAME LOOP
# ============================================
def play_adventure(game_state):
    """Play one complete adventure game"""

    game_state.reset()

    print("\n" + "="*60)
    print("🗺️  YOUR ADVENTURE BEGINS...")
    print("="*60)

    # Generate opening
    story_segment = generate_story_segment(game_state, is_start=True)
    if not story_segment:
        print("❌ Failed to generate story. Please try again.")
        return False

    print(story_segment)
    game_state.add_story_segment(story_segment)
    game_state.increment_iteration()

    # Main story loop
    while game_state.iteration < game_state.max_iterations:

        # Check if this should be the final iteration
        if game_state.is_final_iteration():
            print("\n" + "="*60)
            print("🎭 THE EPIC FINALE APPROACHES...")
            print("="*60)

            # Generate conclusion
            conclusion = generate_story_segment(game_state, is_start=False)
            if conclusion:
                print(conclusion)
                game_state.add_story_segment(conclusion)

            break

        # Get player choice
        choice = get_choice()

        if choice == 'quit':
            print("\n👋 Adventure paused. Until next time!")
            return False

        # Record the choice
        choice_text = f"Choice {choice}"
        game_state.story_history[-1]['choice'] = choice_text

        print("\n" + "="*60)
        print(f"📖 Chapter {game_state.iteration + 1} of {game_state.max_iterations}")
        print("="*60)

        # Generate next segment
        story_segment = generate_story_segment(game_state)
        if not story_segment:
            print("❌ Failed to continue story.")
            return False

        print(story_segment)
        game_state.add_story_segment(story_segment)
        game_state.increment_iteration()

    # Adventure complete
    print("\n" + "="*60)
    print("🎉 THE END 🎉")
    print("="*60)
    print(f"\nYour adventure took {game_state.iteration} turns and was filled with excitement!")

    return True


def check_ollama():
    """Check if Ollama is running and accessible"""
    try:
        response = requests.get("http://localhost:11434/api/tags")
        return response.status_code == 200
    except:
        return False


# ============================================
# MAIN ENTRY POINT
# ============================================
def main():
    """Main program loop"""

    print("="*60)
    print("🎮 CHOOSE YOUR OWN ADVENTURE 🎮")
    print("="*60)
    print("\nAn AI-powered interactive story experience!")
    print("Make choices to shape your destiny in an epic adventure.")
    print("\n" + "="*60 + "\n")

    # Check if Ollama is running
    if not check_ollama():
        print("⚠️  ERROR: Ollama is not running!")
        print("\nPlease start Ollama:")
        print("  1. Run: ollama serve")
        print("  2. Ensure model is installed: ollama pull llama3.2:1b")
        return

    game_state = AdventureState()

    # Main menu loop
    while True:
        choice = input("Ready to begin your adventure? (yes/no/quit): ").strip().lower()

        if choice in ['quit', 'q', 'exit', 'no', 'n']:
            print("\n👋 Farewell, adventurer! May your future quests be legendary!")
            break

        elif choice in ['yes', 'y', '']:
            play_adventure(game_state)

            # Ask to play again
            again = input("\n🎮 Embark on another adventure? (yes/no): ").strip().lower()
            if again not in ['yes', 'y']:
                print("\n👋 Thanks for playing! Your tales will be remembered!")
                break

        else:
            print("Please enter 'yes' or 'no'")

    # Show stats if any games were played
    if game_state.games_played > 0:
        print(f"\n📊 Adventures completed: {game_state.games_played}")
        print("\n✨ May your stories live on forever! ✨\n")


if __name__ == "__main__":
    main()
