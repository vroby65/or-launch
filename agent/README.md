# Manutenzione di or-launch

`or-launch` è il launcher Python per Linux. Legge il credito e il catalogo OpenRouter, presenta due menu `fzf` in ordine modello e harness e avvia Claude Code, Codex, Pi o OpenCode nella directory corrente. Il README documenta uso e dipendenze.

- Cerca `OPENROUTER_API_KEY` prima delle voci Secret Service `openrouter-codex` e `openrouter`. Le nuove chiavi vanno nella prima voce. Passa le credenziali tramite l’ambiente dei client ed evita di scriverle su file, negli argomenti o nei log.
- Mostra il saldo del conto, con ripiego sul limite residuo della chiave. Usa il catalogo abilitato per la chiave e mostra modelli testuali con supporto ai tool e router OpenRouter. Le tariffe del menu sono per milione di token.
- Conserva l’ID completo del modello quando lo passi al client. Per Codex, genera il catalogo dal modello scelto e dal catalogo integrato. Il file temporaneo deve esistere per tutta la sessione e va eliminato all’uscita.

Verifiche dalla directory del progetto.

```bash
python3 -B -m unittest discover -s tests -v
./or-launch --help
```

In un terminale con `fzf`, esegui `./or-launch` e verifica il saldo, la ricerca per ID, le tariffe, la scelta dell’harness e l’annullamento con Esc. Controlla che l’harness riceva il modello scelto e mantenga la directory corrente. Aggiorna questa guida e il README se cambiano configurazione, flusso o comandi di verifica.
