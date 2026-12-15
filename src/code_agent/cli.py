import readline  # noqa: F401  (enables line editing and history in input())
from pathlib import Path

from code_agent import agent, ui


def main() -> None:

    messages: list[dict] = []

    while True:
        try:
            user_input = input(ui.user_prompt(str(Path.cwd().resolve()))).strip()
        except (KeyboardInterrupt, EOFError):
            print()
            break

        if not user_input:
            continue
        if user_input in ["exit", "quit"]:
            break

        messages.append({"role": "user", "content": user_input})

        answer = agent.run(messages)
        ui.agent_answer(answer)
