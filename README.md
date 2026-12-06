# or-launch

Launcher da terminale per usare OpenRouter con Claude Code, Codex, Pi o OpenCode.

```bash
or-launch
```

Avvialo dalla directory su cui vuoi lavorare. Il launcher mostra il credito residuo in USD e apre il catalogo dei modelli disponibili per la tua chiave. Puoi cercare per ID e confrontare i prezzi di input e output per milione di token. Nei terminali stretti i prezzi appaiono sotto l’elenco, per il modello evidenziato. Il catalogo mostra i modelli testuali con supporto ai tool e i router OpenRouter. Premi Invio per confermare il modello e poi scegli l’harness. Esc annulla la selezione.

Se il saldo del conto non è disponibile, il launcher mostra il limite residuo della chiave quando OpenRouter lo fornisce. [API del saldo OpenRouter](https://openrouter.ai/docs/api/api-reference/credits/get-credits)

I modelli `FREE` sono in cima. Premi `Ctrl+F` per vedere solo quelli e `Ctrl+U` per tornare alla lista completa. I modelli a pagamento sono ordinati per somma dei prezzi di input e output per milione di token, con le tariffe variabili o sconosciute in fondo.

## Installazione

Servono Python 3, `fzf` per i menu e almeno uno dei client supportati nel `PATH`. Per usare il portachiavi serve `secret-tool` (pacchetto `libsecret-tools` su Debian, Ubuntu e Mint). Puoi eseguire `./or-launch` o creare un collegamento nel `PATH` dalla directory del progetto.

```bash
git clone --branch it https://github.com/vroby65/or-launch.git
cd or-launch
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/or-launch" "$HOME/.local/bin/or-launch"
```

Il launcher cerca `OPENROUTER_API_KEY`, poi le voci `application=openrouter-codex` e `application=openrouter`, entrambe con `account=default`. Se serve una nuova chiave, la chiede senza visualizzarla e la salva nella voce condivisa con `or-codex`.

## Avvio diretto

Indica il modello e il client per saltare i menu. Gli argomenti dopo `--` vanno al client.

```bash
or-launch --model openai/gpt-oss-20b pi
or-launch --model openai/gpt-oss-20b opencode -- run 'Rispondi con OK'
```

La compatibilità con i modelli dipende anche dall’harness. Claude Code è ottimizzato per i modelli Anthropic. [Integrazione Claude Code di OpenRouter](https://openrouter.ai/docs/guides/coding-agents/claude-code-integration)

[Versione inglese](https://github.com/vroby65/or-launch/tree/main)
