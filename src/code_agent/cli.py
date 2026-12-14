from pathlib import Path

from code_agent import agent


def main() -> None:

    messages: list[dict] = []

    while True:
        try:
            user_input = input(f"{Path.cwd().resolve()} > ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if not user_input:
            continue
        if user_input in ["exit", "quit"]:
            break

        messages.append({"role": "user", "content": user_input})

        answer = agent.run(messages)
        print(f"\nAgent > {answer}\n")
