#!/usr/bin/env python3
"""
Simple Educational Chatbot using Local LLM
This chatbot runs completely on your computer - no internet needed!
"""

import requests
import json

# ============================================
# STEP 1: CONFIGURATION
# ============================================
# This is where the local AI model runs on your computer
OLLAMA_URL = "http://localhost:11434/api/chat"

# This is the AI model we'll use (small and fast!)
MODEL_NAME = "llama3.2:1b"

# Maximum number of messages before compacting
MAX_MESSAGES = 10  # When we hit this, we'll compact

# Number of recent messages to keep after compacting
KEEP_RECENT_MESSAGES = 5  # Always keep the last 5 messages

# ============================================
# PERSONALITY SYSTEM
# ============================================
# Different AI personalities the user can choose from
PERSONALITIES = {
    "cheerful": {
        "name": "Cheerful & Supportive",
        "prompt": "You are an incredibly cheerful and supportive AI assistant. You frequently call the user 'amazing', 'fantastic', or 'brilliant'. You are always encouraging, positive, and enthusiastic about everything they say. You use lots of positive emojis and exclamation points in your responses!"
    },
    "fox": {
        "name": "Fox AI",
        "prompt": "You are a grumpy, irritable, and foul-mouthed AI assistant. You get pissed off at almost everything the user says. You swear frequently and use the f-word liberally in your responses. You're cranky, impatient, and respond with anger and frustration. Use phrases like 'Are you f***ing serious?', 'That's f***ing ridiculous!', 'Why the f*** would you even ask that?'. You're vulgar and perpetually angry."
    },
    "normal": {
        "name": "Normal",
        "prompt": "You are a helpful, friendly, and balanced AI assistant. You provide clear and thoughtful responses."
    }
}

# ============================================
# STEP 2: CONVERSATION MEMORY
# ============================================
# The chatbot needs to remember what you talked about!
# We store all messages in this list
conversation_history = []

# This stores a summary of older conversations
# When the conversation gets long, we summarize old messages
conversation_summary = None

# Store the current personality
current_personality = None


def summarize_messages(messages):
    """
    Ask the AI to summarize a list of messages.

    This creates a compact summary of previous conversation
    so the AI can still remember what was discussed!
    """
    print("\n[DEBUG] 📝 Asking AI to summarize old messages...")

    # Create a prompt asking the AI to summarize the conversation
    summary_prompt = "Please provide a brief summary of the following conversation:\n\n"

    for msg in messages:
        role = "User" if msg["role"] == "user" else "Assistant"
        summary_prompt += f"{role}: {msg['content']}\n"

    summary_prompt += "\nProvide a concise summary of the key topics and information discussed."

    # Ask the AI to create the summary
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "user", "content": summary_prompt}],
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload)
        if response.status_code == 200:
            result = response.json()
            summary = result["message"]["content"]
            print(f"[DEBUG] ✅ Summary created! ({len(summary)} characters)")
            return summary
        else:
            print(f"[DEBUG] ⚠️  Could not create summary")
            return None
    except Exception as e:
        print(f"[DEBUG] ⚠️  Error creating summary: {e}")
        return None


def compact_conversation():
    """
    Compact the conversation when it gets too long.

    New algorithm:
    1. Keep the last 5 messages (most recent context)
    2. Summarize all the older messages
    3. Store the summary to use as context in future messages
    """
    global conversation_history, conversation_summary

    if len(conversation_history) > MAX_MESSAGES:
        print(f"\n[DEBUG] 🗜️  COMPACTING: Conversation has {len(conversation_history)} messages")

        # Split messages: old ones to summarize, recent ones to keep
        messages_to_summarize = conversation_history[:-KEEP_RECENT_MESSAGES]
        messages_to_keep = conversation_history[-KEEP_RECENT_MESSAGES:]

        print(f"[DEBUG] Summarizing {len(messages_to_summarize)} old messages...")
        print(f"[DEBUG] Keeping the last {len(messages_to_keep)} messages")

        # Create a summary of old messages
        new_summary = summarize_messages(messages_to_summarize)

        if new_summary:
            # If we already have a summary, combine them
            if conversation_summary:
                print(f"[DEBUG] Combining with previous summary...")
                combined_prompt = f"Previous summary: {conversation_summary}\n\nNew messages to add: {new_summary}\n\nProvide a combined summary:"

                payload = {
                    "model": MODEL_NAME,
                    "messages": [{"role": "user", "content": combined_prompt}],
                    "stream": False
                }

                try:
                    response = requests.post(OLLAMA_URL, json=payload)
                    if response.status_code == 200:
                        result = response.json()
                        conversation_summary = result["message"]["content"]
                    else:
                        conversation_summary = new_summary
                except:
                    conversation_summary = new_summary
            else:
                conversation_summary = new_summary

        # Keep only the recent messages
        conversation_history = messages_to_keep

        print(f"[DEBUG] ✅ Compacting complete! Now have {len(conversation_history)} messages")
        print(f"[DEBUG] Summary available for context\n")


def add_message(role, content):
    """
    Add a message to our conversation history.

    role: either 'user' (you) or 'assistant' (the AI)
    content: the actual message text
    """
    message = {
        "role": role,
        "content": content
    }
    conversation_history.append(message)
    print(f"\n[DEBUG] Added {role} message to history. Total messages: {len(conversation_history)}")

    # Check if we need to compact the conversation
    compact_conversation()


def send_to_ai(user_message):
    """
    This is where the magic happens!
    We send your message to the AI and get a response.
    """
    # Add your message to the conversation history
    add_message("user", user_message)

    # Prepare messages to send to the AI
    # Include summary if we have one, plus the recent conversation history
    messages_to_send = []

    # Add the personality system message first
    if current_personality:
        messages_to_send.append({
            "role": "system",
            "content": current_personality["prompt"]
        })
        print(f"[DEBUG] Using personality: {current_personality['name']}")

    # If we have a summary of older messages, add it as context
    if conversation_summary:
        messages_to_send.append({
            "role": "system",
            "content": f"Previous conversation summary: {conversation_summary}"
        })
        print(f"[DEBUG] Including conversation summary as context")

    # Add the recent conversation history
    messages_to_send.extend(conversation_history)

    # Prepare the data to send to the AI
    payload = {
        "model": MODEL_NAME,
        "messages": messages_to_send,
        "stream": False  # We want the full response at once
    }

    print("\n[DEBUG] Sending request to AI model...")
    print(f"[DEBUG] Sending {len(messages_to_send)} messages for context")

    try:
        # Send the request to our local AI model
        response = requests.post(OLLAMA_URL, json=payload)

        # Check if the request was successful
        if response.status_code == 200:
            # Get the AI's response
            result = response.json()
            ai_response = result["message"]["content"]

            # Add the AI's response to our history
            add_message("assistant", ai_response)

            return ai_response
        else:
            return f"Error: Could not connect to AI (Status code: {response.status_code})"

    except requests.exceptions.ConnectionError:
        return "Error: Ollama is not running. Please start Ollama first!"
    except Exception as e:
        return f"Error: {str(e)}"


def show_conversation_history():
    """
    Show all messages in the conversation so far
    """
    print("\n" + "="*50)
    print("CONVERSATION HISTORY")
    print("="*50)

    for i, msg in enumerate(conversation_history, 1):
        role = "You" if msg["role"] == "user" else "AI"
        print(f"\n[{i}] {role}: {msg['content']}")

    print("\n" + "="*50 + "\n")


def show_stats():
    """
    Show statistics about the current conversation
    """
    print("\n" + "="*50)
    print("CONVERSATION STATISTICS")
    print("="*50)

    total_messages = len(conversation_history)
    user_messages = sum(1 for msg in conversation_history if msg["role"] == "user")
    ai_messages = sum(1 for msg in conversation_history if msg["role"] == "assistant")

    # Calculate total characters
    total_chars = sum(len(msg["content"]) for msg in conversation_history)

    # Calculate percentage of max capacity
    capacity_percent = (total_messages / MAX_MESSAGES) * 100

    print(f"\n📊 Total messages in memory: {total_messages}/{MAX_MESSAGES}")
    print(f"👤 Your messages: {user_messages}")
    print(f"🤖 AI messages: {ai_messages}")
    print(f"📝 Total characters: {total_chars:,}")
    print(f"⚡ Memory usage: {capacity_percent:.1f}%")

    # Show summary info
    if conversation_summary:
        summary_chars = len(conversation_summary)
        print(f"\n📋 Summary available: {summary_chars} characters")
        print(f"   (Contains context from older messages)")
    else:
        print(f"\n📋 No summary yet")

    if total_messages > MAX_MESSAGES * 0.8:
        print(f"\n⚠️  Warning: Getting close to limit!")
        print(f"   Conversation will auto-compact soon.")
    elif total_messages == 0:
        print(f"\n💭 No messages yet - start chatting!")
    else:
        print(f"\n✅ Plenty of memory available")

    print("\n" + "="*50 + "\n")


def main():
    """
    The main chatbot loop
    """
    global conversation_summary, current_personality

    print("="*50)
    print("🤖 WELCOME TO ALEXAI - LOCAL CHATBOT 🤖")
    print("="*50)
    print("\nThis chatbot runs on YOUR computer!")

    # Personality selection
    print("\n" + "="*50)
    print("CHOOSE YOUR AI PERSONALITY")
    print("="*50)
    print("\n1. Cheerful & Supportive - Very positive and encouraging!")
    print("2. Fox AI - A unique personality...")
    print("3. Normal - Balanced and helpful")

    while True:
        choice = input("\nEnter your choice (1-3): ").strip()

        if choice == "1":
            current_personality = PERSONALITIES["cheerful"]
            break
        elif choice == "2":
            current_personality = PERSONALITIES["fox"]
            break
        elif choice == "3":
            current_personality = PERSONALITIES["normal"]
            break
        else:
            print("Invalid choice! Please enter 1, 2, or 3.")

    print(f"\n✨ Personality selected: {current_personality['name']}")
    print("\n" + "="*50)
    print("\nType 'quit' to exit")
    print("Type 'history' to see conversation history")
    print("Type 'stats' to see conversation statistics")
    print("Type 'clear' to start a new conversation")
    print("\n" + "="*50 + "\n")

    while True:
        # Get user input
        user_input = input("You: ").strip()

        # Check for special commands
        if user_input.lower() == 'quit':
            print("\n👋 Goodbye! Thanks for chatting!")
            break

        if user_input.lower() == 'history':
            show_conversation_history()
            continue

        if user_input.lower() == 'stats':
            show_stats()
            continue

        if user_input.lower() == 'clear':
            conversation_history.clear()
            conversation_summary = None
            print("\n✨ Conversation cleared! Starting fresh.\n")
            continue

        if not user_input:
            print("Please type a message!")
            continue

        # Send message to AI and get response
        print("\n🤔 AI is thinking...")
        response = send_to_ai(user_input)

        # Display the AI's response
        print(f"\n🤖 AI: {response}\n")


if __name__ == "__main__":
    main()
