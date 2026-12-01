# The record: start here

This folder is the working memory of the program. It is meant to be enough, with the files it points to, to resume work without any earlier chat.

## Read in this order

1. [STATE.md](STATE.md): where each track stands and what to do next. Five minutes.
2. [LEDGER.md](LEDGER.md): one row per claim, with its exact statement, sources and what it does **not** imply.
3. [EVIDENCE.md](EVIDENCE.md): where each numerical result comes from and whether it can be re-run.
4. [BRANCHES.md](BRANCHES.md): work that is not on `main`, and open pull requests.
5. [HISTORY.md](HISTORY.md): decisions, corrections and dead ends.
6. [GLOSSARY.md](GLOSSARY.md): what the labels mean, including labels used in two senses.
7. [SOURCES.md](SOURCES.md): what the dissertation and papers supply, and how their numbering maps.
8. [AUDIT_2026-11-30.md](AUDIT_2026-11-30.md): the check made after the reorganization was merged.

The Observatory page [observatory/record.html](../observatory/record.html) shows the ledger, evidence and next steps with filters.

## Rules for each session

- **Start:** read STATE.md, then only the ledger rows for the track you are working on, then their source files.
- **Before proving something new,** search the branch records for it (`offmain-files.csv`, then `git show <commit>:<path>`).
- **Cite** a result by ledger ID and file path. Give equation numbers together with the file name ("equation (3.2) of ..."), never as a bare theorem number.
- **One claim, one row.** A new result gets a row and a source file before any summary calls it done.
- **Say what was checked:** `re-derived`, `re-run`, `statement-read`, `status-line-read` or `reported`.
- **No row here is independently reviewed.** "theorem" means a written proof exists. A passing script or CI run is not a proof.
- **Keep failures.** Obstructions are rows too. Mark replaced material as superseded; do not delete it.
- **End:** update `ledger.json` or `evidence.json`, run `python3 record/tools/build_record.py`, and edit STATE.md.

## Editing

`ledger.json` and `evidence.json` are the sources. `LEDGER.md`, `EVIDENCE.md` and `observatory/record-data.js` are generated.

```bash
python3 record/tools/build_record.py          # regenerate
python3 record/tools/build_record.py --check  # validate IDs, source paths, and that outputs are current
```

The older layers (`docs/`, `research/claims/CLAIM_LEDGER.csv`, the 311-node Proof Atlas) are preserved unchanged as history, apart from the one node and index entries added for the 29 November theorem. Where they disagree with this folder about current status, check the source file.
