# Americana di padel — versione tablet

App per gestire un torneo di padel all'americana dal tablet, senza account.

- **Apri:** https://desk-ndr.github.io/americana-padel/
- **Funziona offline** dopo la prima apertura (i file restano in cache).
- **I dati restano nel browser** del dispositivo: non cancellare i dati di Chrome durante il torneo.
- Su Android: Chrome → menu ⋮ → *Aggiungi a schermata Home*.

Questa è una copia dell'app principale su claude.ai. Per aggiornarla:

```bash
python3 tools/build.py PERCORSO/index.html
```

`tools/seed.json` è il torneo caricato alla prima apertura.
