# Equipment Loan Desk

A local checkout desk for shared equipment. Search the inventory, filter available items, open a loan
record, assign a borrower or check equipment back in. The inventory is versioned JSON for a single operator.
The sample works headlessly with a keyboard script and exports the same scene to ASCII or SVG.

```sh
yerux lock --locked
yerux test --native tests
yerux run --native src/main.yx
yerux run --native src/main.yx -- --interactive --write /tmp/loan-desk.json < fixtures/checkout.txt
yerux run --native src/main.yx -- --open /tmp/loan-desk.json --svg --dark > /tmp/loan-desk.svg
```

The script focuses Search, finds the projector, opens its detail route, records a borrower and switches
theme. Run without a script for the seeded inventory. `--open` reads a saved snapshot. `--write` saves the
final state. Use a separate output path to retain the previous snapshot. Input is limited to 1 MiB and
1,000 unique equipment labels. There are no accounts, network services or concurrent writers.

- [catalog.yx](src/catalog.yx) validates and serializes records and enforces checkout and return rules.
- [desk.yx](src/desk.yx) builds the keyed, virtual inventory and detail form using a navigator and accessible widgets.
- [main.yx](src/main.yx) implements a headless input host and file I/O. `press ACTION`, `type TEXT` and `quit` replay
  the same public event path as the in-process tests.
- [golden/](golden/) contains the initial ASCII and SVG scene. CI also replays the script, reopens the JSON and checks the loan.
