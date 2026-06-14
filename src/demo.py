"""Interactive CLI demo for eComBot v5, developed through Day 8."""

from __future__ import annotations

from agents.support_agent import root_agent
from shared.models import SessionState


def main() -> None:
    state = SessionState(session_id="cli-session")
    print("eComBot v5 Day 8 - type 'q' to quit")
    while True:
        user_text = input("You: ").strip()
        if user_text.lower() in {"q", "quit", "exit"}:
            break
        response = root_agent.handle(user_text, state)
        print(f"{response.agent} [{response.model}]: {response.text}")
        if response.sources:
            print("Sources:", ", ".join(response.sources))


if __name__ == "__main__":
    main()
