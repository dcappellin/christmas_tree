# AGENTS.md — istruzioni per l'agente

Questo file raccoglie le regole operative da seguire quando lavori su questo
progetto. È la fonte di istruzioni condivisa: viene letta sia da me sia da altri
agenti (es. Claude Code).

## Versioning — SemVerDoc

Questo progetto segue la specifica **Semantic Versioning for Documents (SemVerDoc)**
(https://raw.githubusercontent.com/nils-tekampe/semverdoc/refs/heads/master/semverdoc.md),
che a sua volta si basa su semver.org.

### Fonte unica della versione

Il numero di versione è una **singola fonte di verità**, contenuta in
**`version.txt`** alla radice del progetto. Non modificare la versione in nessun
altro file.

### Regole di incremento (X.Y.Z, interi ≥ 0, senza zeri iniziali)

- **PATCH** (`X.Y.Z` → `X.Y.(Z+1)`): fix di bug, refactoring, piccoli errori.
- **MINOR** (`X.Y.Z` → `X.(Y+1).0`): aggiunta o rimozione di informazione.
- **MAJOR** (`X.Y.Z` → `(X+1).0.0`): cambiamenti significativi o strutturali;
  le componenti Y e Z tornano a 0.

Esempio di progresso: `1.0.0` → `1.1.0` → `1.1.1` → `2.0.0`.

### Workflow di rilascio

1. Fai la modifica.
2. Aggiorna `version.txt` con il nuovo numero.
3. `git add version.txt && git commit -m "Bump to X.Y.Z: <descrizione>"`.
4. Crea un tag annotato: `git tag -a vX.Y.Z -m "Release X.Y.Z per SemVerDoc"`.

Una versione, una volta taggata, non deve più cambiare: ogni modifica successiva
è una nuova versione con il suo nuovo tag.

### Leggere la versione corrente

```console
$ git describe --tags HEAD | sed 's/^v//'   # → 1.0.0
$ cat version.txt                            # → 1.0.0
```

### Convenzione dei tag

Tag annotati, prefissi con `v`, es. `v1.0.0`, `v1.1.0`, `v2.0.0`.
