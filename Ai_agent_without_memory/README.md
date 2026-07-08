# 🤖 Groq AI Agent — No Memory

A stateless command-line AI agent powered by the **Groq API**.  
Every message is sent fresh — no conversation history is kept.

## 🚀 Setup

### 1. Install dependencies
```bash
pip install groq python-dotenv
```

### 2. Add your API key
Edit the `.env` file:
```
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```
Get your free API key at 👉 https://console.groq.com

### 3. Run the agent
```bash
python3 agent.py
```

## 🎮 Commands

| Command | Description                |
|---------|----------------------------|
| `help`  | Show available commands    |
| `model` | Show current model name    |
| `clear` | Clear the screen           |
| `exit`  | Quit the agent             |
| `quit`  | Quit the agent             |

## 🧠 Available Groq Models

Set `GROQ_MODEL` in `.env` to any of these:

| Model                       | Speed   | Context |
|-----------------------------|---------|---------|
| `llama-3.3-70b-versatile`   | Fast    | 128K    |
| `llama3-8b-8192`            | Fastest | 8K      |
| `mixtral-8x7b-32768`        | Medium  | 32K     |
| `gemma2-9b-it`              | Fast    | 8K      |

## ❓ Why No Memory?

Each request sends only:
1. A **system prompt** (defines agent personality)
2. The **current user message**

No previous messages are included — making each exchange fully independent.
