# code-agent

A small command-line coding agent. You chat with it in the terminal. It can read and list project files, write files and run shell commands. Each write and each command needs your approval.

This is a learning project, built to understand how a basic agent works. The core is a loop: the LLM either answers or asks for a tool, the tool runs, its result goes back to the LLM, and this repeats until the final answer.

## Run

Create a `.env` file with `API_KEY`, `API_URL` and `MODEL`, then:

```sh
uv run code-agent
```
