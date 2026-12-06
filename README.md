# or-launch

A terminal launcher for using OpenRouter with Claude Code, Codex, Pi, or OpenCode.

```bash
or-launch
```

Run it from the directory you want to work in. The launcher shows your remaining credit in USD and opens the model catalog available to your API key. Search by model ID and compare input and output prices per million tokens. In narrow terminals, the prices for the highlighted model appear below the list. The catalog includes text models with tool support and OpenRouter routers. Press Enter to select a model, then choose a harness. Press Esc to cancel.

If the account balance is unavailable, the launcher shows the remaining key limit when OpenRouter provides it. [OpenRouter balance API](https://openrouter.ai/docs/api/api-reference/credits/get-credits)

`FREE` models appear first. Press `Ctrl+F` to show only those models and `Ctrl+U` to restore the full list. Paid models are sorted by the sum of input and output prices per million tokens, with variable or unknown prices at the end.

## Installation

You need Python 3, `fzf` for the menus, and at least one supported client on your `PATH`. To use the desktop keyring, install `secret-tool` (the `libsecret-tools` package on Debian, Ubuntu, and Mint). Run `./or-launch` from the project directory or create a symbolic link on your `PATH`.

```bash
git clone https://github.com/vroby65/or-launch.git
cd or-launch
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/or-launch" "$HOME/.local/bin/or-launch"
```

The launcher first checks `OPENROUTER_API_KEY`, then the keyring entries `application=openrouter-codex` and `application=openrouter`, both with `account=default`. If a new key is needed, the launcher prompts for it without echoing it and saves it to the entry shared with `or-codex`.

## Direct launch

Specify the model and client to skip the menus. The launcher passes arguments after `--` to the client.

```bash
or-launch --model openai/gpt-oss-20b pi
or-launch --model openai/gpt-oss-20b opencode -- run 'Reply with OK'
```

Model compatibility depends on the harness. Claude Code is optimized for Anthropic models. [OpenRouter integration with Claude Code](https://openrouter.ai/docs/guides/coding-agents/claude-code-integration)

[Italian version](https://github.com/vroby65/or-launch/tree/it)
