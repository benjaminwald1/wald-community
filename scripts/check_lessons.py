"""Checks lesson files before they can be merged. Run it yourself before opening a pull request:
    python scripts/check_lessons.py lessons/*.jsonl
Exits with an error listing every problem. Passing this check does not mean a lesson gets in: every lesson is also
read by a person, and the project owner decides what Wald is trained on."""
import json, re, sys
from wald_env import calc, outputs_ok

LICENSES = {"CC0-1.0", "public-domain", "CC-BY-4.0"}
LANG = re.compile(r"^[a-z]{2,3}(-[A-Za-z0-9]{2,8})?$")
# Text written by an AI chatbot can't be used (see CONTRIBUTING.md). These catch the obvious copy-pastes only.
AI_SIGNS = re.compile(r"as an ai (language )?model|i'?m (chatgpt|claude|gemini|copilot)|openai|anthropic|regenerate response|"
                      r"as a large language model|i don'?t have personal (opinions|experiences)", re.I)
PERSONAL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\b\d{3}[-. ]\d{3}[-. ]\d{4}\b|\b\d{3}-\d{2}-\d{4}\b")


def check_row(row):
    bad = []
    if not isinstance(row, dict):
        return ["not a JSON object"]
    extra = set(row) - {"turns", "license", "source", "author", "language", "memory", "subject"}
    if extra:
        bad.append(f"unknown fields: {', '.join(sorted(extra))}")
    turns = row.get("turns")
    if not isinstance(turns, list) or not 1 <= len(turns) <= 8:
        bad.append("turns must be a list of 1 to 8 {user, wald} pairs")
        turns = []
    if row.get("license") not in LICENSES:
        bad.append(f"license must be one of {sorted(LICENSES)}")
    if row.get("license") == "CC-BY-4.0" and not str(row.get("source", "")).strip():
        bad.append("CC-BY-4.0 needs a source (title, author and link) so the credit can be given")
    if not str(row.get("source", "")).strip():
        bad.append('source is required: "my own writing", or where the text came from')
    if not str(row.get("author", "")).strip():
        bad.append("author is required (your GitHub name)")
    if not LANG.match(str(row.get("language", ""))):
        bad.append('language must be a code like "en", "es" or "pt-BR"')
    for k, t in enumerate(turns):
        if not isinstance(t, dict) or set(t) != {"user", "wald"} or not all(isinstance(t[x], str) and t[x].strip() for x in ("user", "wald")):
            bad.append(f"turn {k + 1}: needs exactly a non-empty user and wald")
            continue
        for who in ("user", "wald"):
            if len(t[who]) > 3000:
                bad.append(f"turn {k + 1}: {who} is over 3,000 characters")
        text = t["user"] + "\n" + t["wald"]
        if AI_SIGNS.search(text):
            bad.append(f"turn {k + 1}: looks like text from an AI chatbot, which can't be used")
        if PERSONAL.search(text):
            bad.append(f"turn {k + 1}: has an email address, phone number or ID number; take personal details out")
        for m in re.findall(r"<<([^<>=\n]{1,80})=([^<>\n]*)>>", t["wald"]):
            if calc(m[0]) != m[1]:
                bad.append(f"turn {k + 1}: calculator <<{m[0]}={m[1]}>> is wrong; the calculator says {calc(m[0])}")
        if "[[run]]" in t["wald"] and not outputs_ok(t["wald"]):
            bad.append(f"turn {k + 1}: a [[run]] output isn't what the code really prints")
    return bad


def main(paths):
    problems, seen, rows = 0, set(), 0
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                if not line.strip():
                    continue
                rows += 1
                try:
                    row = json.loads(line)
                except json.JSONDecodeError as e:
                    print(f"{path}:{n}: not valid JSON ({e.msg})"); problems += 1; continue
                key = json.dumps(row.get("turns"), sort_keys=True) if isinstance(row, dict) else line
                if key in seen:
                    print(f"{path}:{n}: the same lesson is already in this check"); problems += 1
                seen.add(key)
                for b in check_row(row):
                    print(f"{path}:{n}: {b}"); problems += 1
    print(f"{rows} lessons checked, {problems} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
