#!/usr/bin/env python3
"""
Custom AI Chatbot with Memory — Terminal Version
Powered by Groq API | Sliding Window Memory
"""

import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.environ["GROQ_API_KEY"])
MODEL = os.getenv("GROQ_MODEL", "llama3-8b-8192")
MAX_HISTORY = int(os.getenv("MAX_HISTORY_MESSAGES", 20))
SYSTEM_PROMPT = "You are a helpful AI assistant. Be concise and clear."

# ANSI colors
CYAN = "\033[96m"
VIOLET = "\033[95m"
GRAY = "\033[90m"
RESET = "\033[0m"
BOLD = "\033[1m"


def apply_sliding_window(history: list[dict]) -> list[dict]:
    """FIFO pruning: drop oldest message pairs when history exceeds MAX_HISTORY."""
    if len(history) <= MAX_HISTORY:
        return history
    overflow = len(history) - MAX_HISTORY
    overflow += overflow % 2  # always remove full pairs
    return history[overflow:]


def chat(history: list[dict]) -> str:
    windowed = apply_sliding_window(history)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + windowed,
    )
    return response.choices[0].message.content


def main():
    print(f"\n{BOLD}{'─' * 50}{RESET}")
    print(f"{BOLD}  AI Chatbot with Memory  {GRAY}(Groq · {MODEL}){RESET}")
    print(f"{BOLD}{'─' * 50}{RESET}")
    print(f"{GRAY}  Type 'exit' to quit · 'reset' to clear history{RESET}\n")

    history: list[dict] = []

    while True:
        try:
            user_input = input(f"{CYAN}You:{RESET} ").strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{GRAY}Goodbye!{RESET}")
            break

        # Validation gate — block empty inputs
        if not user_input:
            print(f"{GRAY}  (empty input ignored){RESET}")
            continue

        if user_input.lower() == "exit":
            print(f"{GRAY}Goodbye!{RESET}")
            break

        if user_input.lower() == "reset":
            history = []
            print(f"{GRAY}  History cleared.{RESET}\n")
            continue

        history.append({"role": "user", "content": user_input})

        print(f"{VIOLET}AI: {RESET}", end="", flush=True)
        reply = chat(history)
        print(reply)
        print()

        history.append({"role": "assistant", "content": reply})

        # Show window status
        if len(history) >= MAX_HISTORY:
            print(f"{GRAY}  [Sliding window active — keeping last {MAX_HISTORY} messages]{RESET}\n")


if __name__ == "__main__":
    main()
