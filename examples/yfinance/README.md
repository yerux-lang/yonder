# Yfinance

A local personal-finance ledger in Yerux. Its dashboard charts cash flow and
category expenses, with exact integer-cent calculations and a budget gauge.
Browse the virtualized transaction history or add a transaction with a
validated date, category, amount and description. Light and dark themes
share the same widget tree and the choice is saved with the file.

## Run

From this directory, with Yerux 3.11.0:

```sh
yerux lock --locked
yerux test --native tests
yerux build --native src/main.yx -o /tmp/yfinance
/tmp/yfinance --svg > overview.svg
/tmp/yfinance --dark --svg > dark.svg
/tmp/yfinance --page transaction --svg > transaction.svg
```

Open an interactive session in the terminal. Type `show` to see the current
frame, `press ACTION` to use a control, `type TEXT` to edit the focused
field and `quit` to finish. `--page transaction` opens the entry form directly.

```text
press value
type 26.40
press note
type Weekly market
press save
press finance:previous
show
quit
```

The other fields default to the sample date and Food. Change them using
`press day` and `press category`. The categories are Housing, Food, Travel
and Other. Use `press income` to mark an entry as income.

```sh
/tmp/yfinance --empty --budget 1500.00 --page transaction --interactive --write ledger.json
/tmp/yfinance --open ledger.json --page history
/tmp/yfinance --interactive --write sample.json < fixtures/entry.txt
```

Amounts have at most two decimal digits. The versioned JSON saves on
successful session exit only when `--write` is supplied. File replacement
uses an exclusively created, owner-readable and owner-writable sibling file
and rename. Use a single writer for each ledger. The example covers local
manual entry in one currency without account sync.

The framework CI compares the committed [ASCII](golden/demo.ascii),
[light](golden/demo.svg), [dark](golden/dark.svg),
[entry form](golden/transaction.svg) and [reopened history](golden/history.svg)
captures. The latter starts from the sample ledger and replays the checked-in
input transcript before saving, reopening and checking the amount, theme and
private file permissions.
