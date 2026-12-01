"""
P13 - Banking Policy Question Answering using RAG with Citations
================================================================
Command-line app.

Run it (Windows PowerShell or CMD, from this folder):
    python main.py                 -> interactive chat
    python main.py --demo          -> run the built-in demo questions
    python main.py --ask "What is the minimum balance for a savings account?"

No installation is needed for the default offline mode.
For LLM-written answers, put your own GEMINI_API_KEY in a .env file
(never paste a key in chat) and install the packages in requirements.txt.
"""

import argparse
import os
import sys

from rag import BankingRAG

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(BASE_DIR)
POLICIES_DIR = os.path.join(REPO_DIR, "data", "policies")

DEMO_QUESTIONS = [
    "What is the minimum balance for a savings account?",
    "Which documents are accepted as identity proof for KYC?",
    "What is the eligibility for a personal loan?",
    "What is the late payment fee for a credit card?",
    "What is the penalty for premature withdrawal of a fixed deposit?",
    "What is the hostel fee for first year students?",   # not in the documents -> must refuse
]


def show(rag, question):
    result = rag.answer(question)
    print(f"\nQ: {question}")
    print(f"A: {result['answer']}")
    if result["citations"]:
        print("Sources:")
        for cite in result["citations"]:
            print(f"  - {cite}")
    return result


def main():
    parser = argparse.ArgumentParser(description="Banking Policy RAG assistant (P13)")
    parser.add_argument("--demo", action="store_true", help="run the demo questions and exit")
    parser.add_argument("--ask", metavar="QUESTION", help="answer one question and exit")
    args = parser.parse_args()

    rag = BankingRAG(POLICIES_DIR)
    print("Banking Policy Assistant (P13 - RAG with Citations)")
    print(f"Loaded {len(rag.chunks)} policy chunks from {len(os.listdir(POLICIES_DIR))} documents.")

    if args.demo:
        for q in DEMO_QUESTIONS:
            show(rag, q)
        print("\nDemo finished.")
        return

    if args.ask:
        show(rag, args.ask)
        return

    print("Type your question, or 'exit' to stop.")
    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in {"exit", "quit", ""}:
            break
        show(rag, question)


if __name__ == "__main__":
    sys.exit(main())
