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

    def add_story_segment(self, segment, choice=None, choices=None):
        """Add a story segment and the choice made"""
        self.story_history.append({
            'iteration': self.iteration,
            'segment': segment,
            'choice': choice,
            'choices': choices or []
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
        """Build context string from story history - just the story segments"""
        context = ""
        for entry in self.story_history:
            context += f"{entry['segment']}\n\n"
        return context.strip()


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
            "stream": False,
            "options": {
                "num_predict": 500  # Allow up to 500 tokens for the response
            }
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
    prompt = f"""You are a creative adventure game narrator. Tell an engaging, exciting story with vivid descriptions.

IMPORTANT: You MUST respond with valid JSON in this EXACT format:
{{
  "story": "Your story text here with vivid descriptions and multiple sentences.",
  "choices": ["simple action description", "another simple action description"]
}}

CRITICAL RULES:
- The "story" field should be substantial - at least 3-5 sentences with vivid details
- The "choices" array must contain ONLY simple strings, NOT objects
- Each choice should be a SHORT action phrase (under 10 words) like "enter the cave" or "follow the sound"
- Do NOT use nested objects or dictionaries in the choices array
- For final conclusions, set "choices" to an empty array []
- Respond ONLY with valid JSON, no other text

Example correct format:
{{
  "story": "You find yourself at a crossroads in the dark forest. The left path winds deeper into shadow, while the right path seems to lead toward a faint glow in the distance. Strange sounds echo from both directions.",
  "choices": ["take the left path", "take the right path"]
}}"""

    return prompt


def build_story_prompt(game_state, is_start=False):
    """Build the prompt for generating the next story segment"""

    if is_start:
        # Starting prompt
        prompt = f"""Begin an exciting adventure story. This is turn 1 of {game_state.max_iterations}.

Create a compelling opening that sets the scene with vivid details and introduces an interesting situation or challenge.

Respond with JSON containing the story and 2 choices."""

    elif game_state.is_final_iteration():
        # Final iteration - must conclude
        context = game_state.get_story_context()

        prompt = f"""This is the FINAL TURN of the adventure.

THE STORY SO FAR:
{context}

Write the epic conclusion that continues naturally from where the story left off. Resolve the adventure with a dramatic, satisfying ending.

Respond with JSON where "story" contains the finale and "choices" is an empty array []."""

    else:
        # Middle iteration
        context = game_state.get_story_context()
        remaining = game_state.iterations_remaining()

        prompt = f"""Continue the adventure story. {remaining} turns remaining until the finale.

THE STORY SO FAR:
{context}

Continue the story naturally from where it left off. Increase tension and stakes.

Respond with JSON containing the story and 2 new choices."""

    return prompt


def generate_story_segment(game_state, is_start=False):
    """Generate the next story segment with choices"""

    messages = [
        {"role": "system", "content": build_system_prompt(game_state)},
        {"role": "user", "content": build_story_prompt(game_state, is_start)}
    ]

    # Debug output
    print("\n" + "="*60)
    print("🐛 DEBUG: PROMPT SENT TO AI")
    print("="*60)
    print("\n[SYSTEM PROMPT]")
    print(messages[0]["content"])
    print("\n[USER PROMPT]")
    print(messages[1]["content"])
    print("\n" + "="*60)
    print("🐛 END DEBUG")
    print("="*60)

    print("\n🤔 The narrator is crafting the story...\n")
    response = call_ai(messages)

    if not response:
        return None

    # Parse JSON response
    try:
        # Try to extract JSON if there's extra text around it
        import re
        json_match = re.search(r'\{.*\}', response, re.DOTALL)

        if not json_match:
            # Try to repair incomplete JSON (missing closing brace)
            if response.strip().startswith('{') and not response.strip().endswith('}'):
                print("⚠️  Warning: Attempting to repair incomplete JSON...")
                json_str = response.strip()
                # Count braces to see if we need to close
                open_braces = json_str.count('{')
                close_braces = json_str.count('}')
                if open_braces > close_braces:
                    json_str += '}' * (open_braces - close_braces)
                    try:
                        parsed = json.loads(json_str)
                        json_match = True  # Set flag to continue
                    except:
                        json_match = None

            if not json_match:
                print("❌ Error: Could not find JSON in AI response")
                print("\n🐛 DEBUG: RAW AI RESPONSE:")
                print("="*60)
                print(response)
                print("="*60)
                return None

        if json_match and json_match is not True:
            json_str = json_match.group(0)
            parsed = json.loads(json_str)

        # Validate structure
        if "story" not in parsed:
            print("❌ Error: AI response missing 'story' field")
            print("\n🐛 DEBUG: RAW AI RESPONSE:")
            print("="*60)
            print(response)
            print("="*60)
            return None
        if "choices" not in parsed:
            parsed["choices"] = []

        return parsed

    except json.JSONDecodeError as e:
        print(f"❌ Error: Failed to parse AI response as JSON: {e}")
        print("\n🐛 DEBUG: RAW AI RESPONSE:")
        print("="*60)
        print(response)
        print("="*60)
        return None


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
    story_data = generate_story_segment(game_state, is_start=True)
    if not story_data:
        print("❌ Failed to generate story. Please try again.")
        return False

    # Display story
    print(story_data['story'])

    # Display choices
    if story_data.get('choices'):
        print("\nWhat do you do?")
        for i, choice in enumerate(story_data['choices'], 1):
            print(f"{i}. {choice}")

    # Store just the story text initially (choice will be added later)
    game_state.add_story_segment(story_data['story'], choices=story_data.get('choices', []))
    game_state.increment_iteration()

    # Main story loop
    while game_state.iteration < game_state.max_iterations:

        # Check if this should be the final iteration
        if game_state.is_final_iteration():
            print("\n" + "="*60)
            print("🎭 THE EPIC FINALE APPROACHES...")
            print("="*60)

            # Generate conclusion
            conclusion_data = generate_story_segment(game_state, is_start=False)
            if conclusion_data:
                print(conclusion_data['story'])
                # Append choice to previous segment for context
                if game_state.story_history:
                    last_entry = game_state.story_history[-1]
                    if last_entry['choices']:
                        # Get actual choice text from previous choices
                        last_choice_idx = choice - 1  # choice is 1 or 2
                        choice_text = last_entry['choices'][last_choice_idx]
                        # Update segment to include the action taken
                        last_entry['segment'] = last_entry['segment'] + f"\n\nYou {choice_text}"
                        last_entry['choice'] = choice_text
                game_state.add_story_segment(conclusion_data['story'])

            break

        # Get player choice
        choice = get_choice()

        if choice == 'quit':
            print("\n👋 Adventure paused. Until next time!")
            return False

        # Get the actual choice text from the choices array
        current_entry = game_state.story_history[-1]
        choice_idx = choice - 1  # choice is 1 or 2, array is 0-indexed
        choice_text = current_entry['choices'][choice_idx]

        # Update the last segment to include the action taken
        current_entry['segment'] = current_entry['segment'] + f"\n\nYou {choice_text}"
        current_entry['choice'] = choice_text

        print("\n" + "="*60)
        print(f"📖 Chapter {game_state.iteration + 1} of {game_state.max_iterations}")
        print("="*60)

        # Generate next segment
        story_data = generate_story_segment(game_state)
        if not story_data:
            print("❌ Failed to continue story.")
            return False

        # Display story
        print(story_data['story'])

        # Display choices
        if story_data.get('choices'):
            print("\nWhat do you do?")
            for i, ch in enumerate(story_data['choices'], 1):
                print(f"{i}. {ch}")

        game_state.add_story_segment(story_data['story'], choices=story_data.get('choices', []))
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
