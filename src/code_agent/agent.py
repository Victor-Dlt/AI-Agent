from code_agent import config, llm, tools, ui


def run(messages: list[dict]) -> str:
    """Run the agent loop until the model answers without calling a tool."""
    for _ in range(config.MAX_TURNS):
        response = llm.complete(messages, tools=tools.schemas())

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return llm.extract_text(response)

        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue

            ui.tool_call(block.name, block.input)
            result = tools.execute(block.name, block.input)
            ui.tool_result(result.content, result.is_error)

            results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result.content,
                    "is_error": result.is_error,
                }
            )

        messages.append({"role": "user", "content": results})

    stop_message = "[Stopped: maximum number of turns reached]"
    messages.append({"role": "assistant", "content": stop_message})
    return stop_message
