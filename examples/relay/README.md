# Relay

An in-process chat with two rooms and two local identities. Click an author's
button in a thread to open the full message and scroll through it. Messages
last for the current session.

```sh
yerux build --native src/main.yx -o ./relay
./relay --svg > relay.svg
./relay --talk
```

In talk mode, enter a line to post. Use `/switch` to change sender,
`/studio` or `/lobby` to change rooms, and `/quit` to exit.
