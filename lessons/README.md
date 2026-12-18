# Lesson format

One lesson per line, in a `.jsonl` file named `<your-github-name>-<topic>.jsonl`. A lesson is a short chat that shows Wald
giving a great answer.

```json
{"turns": [{"user": "What is 15% of 80?", "wald": "15% of 80 is 0.15 × 80 = <<0.15*80=12>> 12."}], "license": "CC0-1.0", "source": "my own writing", "author": "your-github-name", "language": "en", "subject": "maths"}
```

| Field | Required | What |
|---|---|---|
| `turns` | yes | 1 to 8 `{"user": ..., "wald": ...}` pairs, in order |
| `license` | yes | `CC0-1.0` (your own writing), `public-domain`, or `CC-BY-4.0` |
| `source` | yes | `"my own writing"`, or the title, author and link of what you used |
| `author` | yes | your GitHub name |
| `language` | yes | a language code: `en`, `es`, `hi`, `sw`, `pt-BR`... |
| `subject` | no | e.g. `maths`, `history`, `biology`, `writing` |

## What makes a good lesson

- **Right, short and clear.** Answer the question first, then explain only as much as helps.
- **Honest.** If something can't be known ("who will win next year?"), Wald says so instead of guessing.
- **Uses the tools.** Arithmetic goes through the calculator: `<<expression=result>>`. The check script recomputes it.
- **Sounds like a person.** Plain words, no "Certainly! Great question!".
- **Teaches a skill, not one sentence.** Several lessons with different wording beat one.

See [../examples/drills-sample.jsonl](../examples/drills-sample.jsonl) for lessons made by `tools/drills.py`.

All lessons in this folder are public domain under [CC0](LICENSE-CC0), except those marked `CC-BY-4.0`.
