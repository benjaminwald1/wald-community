# Contributing to Wald

Thank you for helping. Please read all of this before you send anything: a contribution that breaks a rule here can't be
used, however good it is.

## The rules

1. **Write it yourself, or use public-domain or CC BY text only.**
   - Your own writing: license `CC0-1.0`.
   - Public-domain text (for example, books whose copyright has run out): license `public-domain`, and name the source.
   - Text under Creative Commons Attribution 4.0 (CC BY 4.0): license `CC-BY-4.0`, with the title, author and link in `source`.
   - Nothing else: no "share-alike" (CC BY-SA), "non-commercial" (NC) or "no derivatives" (ND) text, nothing copied from
     textbooks, websites, Wikipedia (it is CC BY-SA), or anything else you don't have the right to give.
2. **No AI-written text.** Don't paste anything written by ChatGPT, Claude, Gemini, Copilot, Llama or any other AI, and don't
   use one to "polish" your lesson. Wald is trained only on human writing and on text made by its own code (drills). Code you
   contribute may be written with any tools you like, as long as you understand it and it's yours to give.
3. **No personal information.** No real names (except famous people in a factual lesson), addresses, phone numbers, emails,
   school names, photos, or anything about a real private person, including you.
4. **Correct answers only.** Use Wald's calculator for arithmetic (`<<12*7=84>>`), and check facts. A lesson that teaches a
   wrong answer does more harm than no lesson.
5. **Be kind.** See the [Code of Conduct](CODE_OF_CONDUCT.md).

## Sign-off (required)

Every commit must end with a sign-off line, which says you agree to the [Developer Certificate of Origin](DCO): that you
wrote it or have the right to give it, under this project's licenses.

```
Signed-off-by: Your Name <your-email@example.com>
```

`git commit -s` adds it for you. Pull requests without it can't be merged.

## How to send lessons

1. Read [lessons/README.md](lessons/README.md) for the format.
2. Put your lessons in a new file: `lessons/<your-github-name>-<topic>.jsonl`, one lesson per line.
3. Run `python scripts/check_lessons.py lessons/<your-file>.jsonl` and fix every problem it lists.
4. Open a pull request. The same check runs automatically.
5. A person reads every lesson. The owner decides what is merged and what Wald is trained on.

## How to report a mistake

Use the "Wald got it wrong" issue form. Copy the question and Wald's answer exactly, and say what the right answer is and how
you know. Don't include anything personal from your chat.

## Code

`tools/wald_tools.py` (Wald's calculator, solver and safe code runner) and `tools/drills.py` (practice chats made by code) are
copies of the files Wald's trainer uses. Improvements are welcome. Keep them dependency-free (sympy only for the solver), and
keep the code runner safe: it must never be able to touch files, the network or the system.

## What happens to your contribution

- Lessons are public domain (CC0) or keep their CC BY credit: anyone may use them.
- Code is under Apache 2.0.
- The owner may use any contribution to train Wald, and keeps the trained model, which is not part of this repository.
- You're credited in [CONTRIBUTORS.md](CONTRIBUTORS.md).
