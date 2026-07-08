#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════╗
║         GROQ AI AGENT  —  No Memory         ║
║   Each message is sent fresh, no history.   ║
╚══════════════════════════════════════════════╝
"""

import os
import sys
import time
from dotenv import load_dotenv
from groq import Groq

# ── Load environment variables ────────────────────────────────────────────────
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL   = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

SYSTEM_PROMPT = """You are a helpful, concise, and friendly AI assistant.
Answer questions clearly and accurately. If you don't know something, say so honestly."""

# ── ANSI color helpers ────────────────────────────────────────────────────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
DIM    = "\033[2m"

def clr(text: str, color: str) -> str:
    return f"{color}{text}{RESET}"

def print_banner():
    banner = f"""
{CYAN}{BOLD}
  ██████╗ ██████╗  ██████╗  ██████╗      █████╗  ██████╗ ███████╗███╗   ██╗████████╗
 ██╔════╝ ██╔══██╗██╔═══██╗██╔═══██╗    ██╔══██╗██╔════╝ ██╔════╝████╗  ██║╚══██╔══╝
 ██║  ███╗██████╔╝██║   ██║██║   ██║    ███████║██║  ███╗█████╗  ██╔██╗ ██║   ██║   
 ██║   ██║██╔══██╗██║   ██║██║▄▄ ██║    ██╔══██║██║   ██║██╔══╝  ██║╚██╗██║   ██║   
 ╚██████╔╝██║  ██║╚██████╔╝╚██████╔╝    ██║  ██║╚██████╔╝███████╗██║ ╚████║   ██║   
  ╚═════╝ ╚═╝  ╚═╝ ╚═════╝  ╚══▀▀═╝     ╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═══╝   ╚═╝   
{RESET}"""
    print(banner)
    context = "256K ctx" if "kimi" in MODEL.lower() else ""
    model_label = f"{MODEL}  {clr('(' + context + ')', DIM)}" if context else MODEL
    print(clr(f"  Model  : ", YELLOW) + clr(model_label, YELLOW))
    print(clr(f"  Memory : OFF  (stateless — no history kept)", DIM))
    print(clr("  Type 'exit' or 'quit' to stop. Type 'help' for commands.\n", DIM))
    print(clr("-" * 80, DIM))

def print_help():
    help_text = f"""
{BOLD}Available Commands:{RESET}
  {clr('help',    GREEN)}   — Show this help message
  {clr('model',   GREEN)}   — Show the current model being used
  {clr('clear',   GREEN)}   — Clear the screen
  {clr('exit',    GREEN)}   — Exit the agent
  {clr('quit',    GREEN)}   — Exit the agent
"""
    print(help_text)

def chat(client: Groq, user_message: str, retries: int = 3) -> str:
    """
    Send a single stateless message to the Groq API.
    No conversation history is maintained — each call is independent.
    Retries up to `retries` times on timeout or transient errors.
    """
    for attempt in range(1, retries + 1):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system",  "content": SYSTEM_PROMPT},
                    {"role": "user",    "content": user_message},
                ],
                temperature=0.7,
                max_tokens=1024,
                stream=True,   # stream tokens for a snappier feel
            )

            full_reply = ""
            print(f"\n{clr('Agent >', CYAN)} ", end="", flush=True)
            for chunk in response:
                delta = chunk.choices[0].delta.content or ""
                print(delta, end="", flush=True)
                full_reply += delta
            print("\n")
            return full_reply

        except Exception as e:
            err_str = str(e).lower()
            is_timeout = "timeout" in err_str or "timed out" in err_str
            if attempt < retries:
                wait = attempt * 2  # exponential-ish backoff: 2s, 4s
                label = "Timeout" if is_timeout else "Error"
                print(clr(f"\n[{label}] {e}  — retrying ({attempt}/{retries - 1}) in {wait}s…", YELLOW))
                time.sleep(wait)
            else:
                # Final attempt failed — re-raise so the caller can handle it
                raise
    return ""

def main():
    # ── Validate API key ──────────────────────────────────────────────────────
    if not API_KEY or API_KEY == "your_groq_api_key_here":
        print(clr("\n[ERROR] GROQ_API_KEY not set.", RED))
        print(clr("  -> Open the .env file and paste your Groq API key.\n", YELLOW))
        sys.exit(1)

    client = Groq(api_key=API_KEY, timeout=60.0)  # 60-second timeout

    print_banner()

    while True:
        try:
            user_input = input(f"{clr('You   >', GREEN)} ").strip()
        except (KeyboardInterrupt, EOFError):
            print(clr("\n\n  Goodbye!\n", CYAN))
            break

        if not user_input:
            continue

        # ── Built-in commands ─────────────────────────────────────────────────
        cmd = user_input.lower()
        if cmd in ("exit", "quit"):
            print(clr("\n  Goodbye!\n", CYAN))
            break
        elif cmd == "help":
            print_help()
            continue
        elif cmd == "model":
            print(clr(f"\n  Current model: {MODEL}\n", YELLOW))
            continue
        elif cmd == "clear":
            os.system("clear")
            print_banner()
            continue

        # ── Send to Groq ──────────────────────────────────────────────────────
        try:
            chat(client, user_input)
        except Exception as e:
            err_str = str(e).lower()
            if "timeout" in err_str or "timed out" in err_str:
                print(clr(f"\n[ERROR] Request timed out after all retries.", RED))
                print(clr("  -> Check your network or try a lighter model (e.g. llama-3.1-8b-instant)\n", YELLOW))
            else:
                print(clr(f"\n[ERROR] {e}\n", RED))

if __name__ == "__main__":
    main()
