from code_agent import llm


def main() -> None:

    messages: list[dict] = []

    while True:
        try:
            user_input = input(">> ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if not user_input:
            continue
        if user_input in ["exit", "quit"]:
            break

        messages.append({"role": "user", "content": user_input})

        response = llm.complete(messages)

        messages.append({"role": "assistant", "content": response.content})

        print(f"\n --> {llm.extract_text(response)}\n")
