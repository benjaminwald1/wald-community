# Help teach Wald

**Wald Scratch** is an AI being built from scratch: its own model, trained only on public-domain and openly licensed text,
never on answers written by other companies' chatbots. Talk to it at [askwald.com](https://askwald.com/?model=scratch), and read the overview at [askwald.com/help](https://askwald.com/help).

It's still young. On its hidden multiple-choice test it gets about 44% right (guessing gets 25%), and it still slips on things
a ten-year-old knows. This repository is where anyone in the world can help it get better.

## The biggest need: GPUs

Wald Scratch trains on rented and free GPUs, and GPU time is what holds it back most. A bigger, smarter version needs many
hours on data-center GPUs (A100, H100, TPUs or similar). If you, your company, school or lab can give **cloud GPU credits**
or **GPU hours**, say so on [Discord](https://discord.gg/ZTTRXWqZJ) or in [Discussions](../../discussions). Supporters are
thanked by name, if they want. Please don't send money: Wald only accepts GPU time and credits, and the owner agrees every
offer before it's used.

## Other ways to help

The quickest: open [askwald.com](https://askwald.com/?model=scratch), ask Wald Scratch something you know, and tap the flag
under any wrong answer. No account needed.

| What | Where | Skill needed |
|---|---|---|
| **Report a mistake** in detail | [Open a "Wald got it wrong" issue](../../issues/new?template=wrong-answer.yml) | None |
| **Write lessons**: short chats showing a good answer | `lessons/` ([format](lessons/README.md)) | Know a subject well |
| **Add your language**: lessons in languages Wald is weak in | `lessons/` | Speak the language |
| **Write drills**: code that makes thousands of correct practice chats | `tools/drills.py` | Python |
| **Improve Wald's tools**: calculator, equation solver, safe code runner | `tools/wald_tools.py` | Python |
| **Ideas and questions** | [Discussions](../../discussions) | None |
| **Chat with other helpers** | [Discord](https://discord.gg/ZTTRXWqZJ) | None |

Start with [CONTRIBUTING.md](CONTRIBUTING.md): it has the rules every contribution must follow.

## Who owns what

Wald is open to help, but it has one owner (GitHub: benjaminwald1), who has the final say.

- **Shared with everyone:** everything in this repository. Code is under the [Apache License 2.0](LICENSE); lessons are
  dedicated to the public domain under [CC0](lessons/LICENSE-CC0), so anyone can use them, not just Wald.
- **Kept by the owner:** the name "Wald" and its logo ([TRADEMARK.md](TRADEMARK.md)), the official Wald model and its
  weights (all rights reserved, not licensed to anyone: see [NOTICE](NOTICE)), the training code, askwald.com and the
  Wald apps.
- **Decided by the owner:** which contributions are merged, and which are used to train Wald. A merged lesson is not
  guaranteed to be trained on.

Everyone who helps is credited in [CONTRIBUTORS.md](CONTRIBUTORS.md).

Merged lessons are also published as a dataset on Hugging Face: [askwald/community-lessons](https://huggingface.co/datasets/askwald/community-lessons).

## Try the tools

```bash
cd scripts
python make_drills.py 5               # five practice chats, made by code
python check_lessons.py ../lessons/*.jsonl   # check lessons before you send them
```

Python 3.10+ only; `pip install sympy` if you want the equation solver.
