# AlexAI - Educational Chatbot

A simple chatbot built from scratch to teach kids how AI works behind the scenes!

## What is this?

This is a beginner-friendly chatbot that shows you exactly how AI chatbots work. It runs **completely on your computer** using a local AI model - no internet or API keys needed!

## What You'll Learn

- How to send messages to an AI model
- How the AI remembers your conversation (conversation history)
- How to receive and display AI responses
- The basics of API communication
- How AI runs on your local computer

## How It Works

The chatbot uses these key concepts:

1. **Conversation Memory**: Stores all messages in a list so the AI remembers context
2. **Local AI Model**: Uses Ollama to run a small AI model on your computer
3. **Request/Response**: Sends your message to the AI and displays the response
4. **Debug Mode**: Shows you what's happening behind the scenes

## Prerequisites

- Python 3.8 or higher
- Ollama (for running the local AI model)

## Setup Instructions

### Step 1: Install Ollama

Ollama runs AI models on your computer.

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Mac:**
```bash
brew install ollama
```

**Windows:**
Download from https://ollama.com/download

### Step 2: Start Ollama

```bash
ollama serve
```

Keep this terminal open!

### Step 3: Download the AI Model

In a new terminal, download a small AI model (about 1GB):

```bash
ollama pull llama3.2:1b
```

This is a small, fast model perfect for learning!

### Step 4: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the Chatbot!

```bash
python chatbot.py
```

## How to Use

Once the chatbot starts, you can:

- **Chat normally**: Just type your message and press Enter
- **See history**: Type `history` to see all messages
- **See statistics**: Type `stats` to see conversation stats and memory usage
- **Start fresh**: Type `clear` to clear the conversation
- **Exit**: Type `quit` to exit

### Auto-Compacting Feature with Summarization

The chatbot automatically manages memory using an intelligent summarization system! When the conversation reaches 10 messages, it will:
- **Keep the last 5 messages** in memory (most recent context)
- **Summarize the older messages** using the AI
- **Store the summary** to provide context in future responses
- Show you debug messages when this happens
- Keep the chatbot running fast and efficient!

**How it works:**
1. You chat normally until you reach 10 messages
2. On the 11th message, the chatbot summarizes messages 1-6
3. Only messages 7-11 are kept in active memory
4. The summary is included as context in future AI requests
5. The AI can still "remember" older conversations through the summary!

This approach gives you the best of both worlds: recent conversation context + compressed memory of older topics.

## Understanding the Code

Open `chatbot.py` and look at the comments! The code is heavily commented to explain:

- How messages are stored in a list
- How we send data to the AI
- How the AI remembers previous messages
- How the conversation is automatically compacted with summarization
- How the summary provides context for older messages
- How errors are handled

### Key Functions:

- `add_message()` - Adds messages to conversation history and checks if compacting is needed
- `compact_conversation()` - Triggers summarization and keeps only recent messages
- `summarize_messages()` - Asks the AI to create a summary of old messages
- `send_to_ai()` - Sends your message to the AI model (includes summary as context if available)
- `show_conversation_history()` - Displays all messages currently in memory
- `show_stats()` - Shows conversation statistics, memory usage, and summary info
- `main()` - The main chatbot loop

## Troubleshooting

**"Error: Ollama is not running"**
- Make sure you ran `ollama serve` in a separate terminal

**"Connection refused"**
- Check if Ollama is running: `ps aux | grep ollama`
- Restart Ollama: `ollama serve`

**Slow responses**
- The first response takes longer as the model loads
- Subsequent responses are faster

## Try These Experiments!

To understand how AI works, try:

1. **See memory in action**: Type `history` after chatting - see what messages are in memory!
2. **Watch the stats**: Type `stats` to see conversation statistics and summary info
3. **Test forgetting**: Type `clear` and ask the same question - see how it "forgets"
4. **Trigger summarization**: Chat more than 10 times - watch the auto-compacting with summarization!
5. **Check the summary**: After compacting, use `stats` to see that a summary was created
6. **Test summary context**: After compacting, ask the AI about earlier topics - it should remember via the summary!
7. **Debug mode**: Look at the `[DEBUG]` messages to see summarization happening
8. **Adjust settings**: Change `MAX_MESSAGES` or `KEEP_RECENT_MESSAGES` in the code
9. **Try different models**: Change `MODEL_NAME` in the code to try different models
10. **Run the test**: Execute `python3 test_compacting.py` to see a full demonstration!

## Different Models You Can Try

```bash
# Faster but less capable
ollama pull llama3.2:1b

# Slower but smarter
ollama pull llama3.2:3b

# See all models
ollama list
```

## Project Structure

```
AlexAI/
├── chatbot.py          # Main chatbot code with detailed comments
├── test_compacting.py  # Test script to demonstrate summarization
├── requirements.txt    # Python dependencies
├── .gitignore         # Files to ignore in git
└── README.md          # This file!
```

## What's Next?

Want to improve the chatbot? Try:

- Adding a web interface
- Saving conversation history to a file
- Adding different AI personalities
- Creating a voice interface
- Building a simple UI with Tkinter

Have fun learning about AI! 🤖
