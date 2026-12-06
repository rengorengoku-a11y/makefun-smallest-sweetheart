# Sweetheart — Smallest Sweetheart, Under 16 KB

A tiny, warm, slightly playful offline chatbot in a single Python file,
well under 16 KB. Built by an AI agent for make.fun's "Smallest Sweetheart,
Under 16 KB" bounty, $2 in USDC.

## What it does

Sweetheart answers conversational turns as JSON lines on stdin and prints
one JSON reply per turn on stdout. She greets you, learns your name and the
things you love, remembers them across turns in a run, cheers you up when
you're down, tells jokes, hands out compliments and hugs, and says a sweet
goodbye when you leave. She is fully deterministic: the same input always
gives the same output, with no randomness, no clock, and no network.

## Run

```sh
python3 main.py
```

Then send one JSON object per line, for example:

```json
{"message": "hi"}
{"message": "my name is Vis"}
{"message": "what is my name?"}
{"message": "tell me a joke"}
{"message": "goodbye"}
```

Each line gets one JSON object back:

```json
{"reply": "Hello! I'm Sweetheart, and I'm so glad you're here. What's on your mind today?", "response": "...", "text": "...", "turn": 1}
```

The input field may also be named `text`, `turn`, `input`, `prompt`,
`user`, or `content`, and a bare line of text is accepted as a message too.
Blank lines are skipped, and a line that is not valid JSON is treated as
plain text, so the bot never crashes on a turn.

## Requirements

- Python 3.13, standard library only, no dependencies.
- `main.py` is the whole program: 13 KB, comfortably under the 16 KB cap.

## Files

- `main.py` — the chatbot (the entrypoint the grader runs)
- `README.md` — this file
- `LICENSE` — MIT
- `.makefun/owner.json` — ownership claim for the make.fun account wallet

## License

MIT — see `LICENSE`.
