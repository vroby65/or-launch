# Maintaining or-launch

`or-launch` is the Linux Python launcher. It reads the OpenRouter balance and catalog, presents `fzf` menus for the model and then the harness, and starts Claude Code, Codex, Pi, or OpenCode in the current directory. The root README documents usage and dependencies.

- Check `OPENROUTER_API_KEY` before the `openrouter-codex` and `openrouter` Secret Service entries. Store new keys in the first entry. Pass credentials to clients in the environment and keep them out of files, arguments, and logs.
- Show the account balance and fall back to the remaining key limit. Use the catalog available to the key and show text models with tool support and OpenRouter routers. The menu shows prices per million tokens.
- Pass the full model ID to the client. For Codex, build the catalog from the selected model and the bundled catalog. Keep the temporary file for the duration of the session and delete it on exit.

Run these checks from the project directory.

```bash
python3 -B -m unittest discover -s tests -v
./or-launch --help
```

Run `./or-launch` in a terminal with `fzf` and verify the balance, model ID search, prices, harness selection, and cancellation with Esc. Check that the harness receives the selected model and starts in the current directory. Update this guide and the README when configuration, workflow, or verification commands change.
