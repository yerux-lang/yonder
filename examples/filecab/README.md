# File Cabinet

Browse a directory, inspect file type and size, and create subfolders. The
scene uses a sortable table with selection and pagination. Run from this
directory with Yerux 3.11.0.

```sh
yerux build --native src/main.yx -o /tmp/filecab
/tmp/filecab --open fixtures/library
printf 'open projects\nopen notes.txt\nup\nquit\n' | /tmp/filecab --browse
/tmp/filecab --svg > /tmp/filecab.svg
```

In the terminal, use `open NAME`, `up`, `mkdir NAME` and `quit`. Name a
single entry in the active directory. A symbolic link is shown as a link
with metadata. Browsing and creating folders use UTF-8 paths. The app uses
the launching account's filesystem permissions.
