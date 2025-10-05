#!/usr/bin/env python3
"""
Test script to demonstrate the new compacting mechanism
"""

import chatbot

print("="*60)
print("TESTING NEW COMPACTING WITH SUMMARIZATION")
print("="*60)

# Manually add 10 messages
print("\n1. Adding 10 messages to reach the limit...")
for i in range(5):
    chatbot.conversation_history.append({
        'role': 'user',
        'content': f'Tell me about topic {i+1}'
    })
    chatbot.conversation_history.append({
        'role': 'assistant',
        'content': f'Topic {i+1} is very interesting and has many aspects to explore.'
    })

print(f"   ✓ Current messages: {len(chatbot.conversation_history)}")
chatbot.show_stats()

# Add one more message - this should trigger compacting
print("\n2. Adding 11th message (should trigger compacting)...")
print("   This will:")
print("   - Summarize the first 6 messages")
print("   - Keep only the last 5 messages")
print("   - Store the summary for future context")
print()

# Use the actual chatbot to add a message (will trigger compacting)
try:
    response = chatbot.send_to_ai("Tell me about the weather")
    print(f"\n🤖 AI Response: {response[:100]}...")
except Exception as e:
    print(f"Error: {e}")

print("\n3. Final state after compacting:")
chatbot.show_stats()

print("\n4. Conversation history:")
chatbot.show_conversation_history()

if chatbot.conversation_summary:
    print("\n5. Summary of old messages:")
    print("="*60)
    print(chatbot.conversation_summary)
    print("="*60)

print("\n✅ Test complete!")
