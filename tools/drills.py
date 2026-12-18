# ---- Drills: practice chats written by code, not by an AI (2026-12-16, owner: "make the model noticeably smarter" on the
# free Colab GPU). Each one targets a mistake seen live on askwald.com: "5+5 is 5", dividing instead of multiplying in a
# word problem, agreeing with a wrong sum, inventing a World Cup winner, answering "hi" with a made-up job. Every number is
# computed here and written with the calculator (<<sum=result>>), so a drill can't teach a wrong answer. Same row format as
# the teacher's chats: ([(user, wald), ...], None). Varied wording so it learns the skill, not one sentence.

def drills(n, seed=0):
    rng = random.Random(seed)
    C = lambda e: calc(e)  # the calculator's exact result text
    pick = rng.choice

    def money(v):
        return f"{float(v):.2f}"

    def arithmetic():
        a, b = rng.randint(1, 60 if rng.random() < 0.6 else 999), rng.randint(1, 60 if rng.random() < 0.6 else 999)
        op, word = pick([("+", ["plus", "+", "and"]), ("-", ["minus", "-"]), ("*", ["times", "*", "x", "multiplied by"]), ("/", ["divided by", "/"])])
        if op == "/":
            a = a * b  # whole answers mostly
        if op == "-" and rng.random() < 0.7:
            a, b = max(a, b), min(a, b)
        w = pick(word)
        q = pick([f"what is {a}{w if w in '+-*/' else ' ' + w + ' '}{b}", f"What's {a} {w} {b}?", f"{a} {w} {b}", f"whats {a}{w}{b}",
                  f"Can you work out {a} {w} {b}?", f"quick: {a} {w} {b}?", f"How much is {a} {w} {b}?"])
        if w == "and":
            q = pick([f"add {a} and {b}", f"What do {a} and {b} add up to?", f"sum of {a} and {b}?"])
        e = f"{a}{op}{b}"
        sym = {"*": "×", "/": "÷"}.get(op, op)
        return [(q, pick([f"{a} {sym} {b} = <<{e}={C(e)}>> {C(e)}.", f"<<{e}={C(e)}>> {C(e)}.", f"It's <<{e}={C(e)}>> {C(e)}."]))]

    def word_problem():
        kind = rng.randint(0, 3)
        if kind == 0:  # distance = speed x time, then a what-if
            s, t, k = rng.choice([30, 40, 45, 50, 55, 60, 65, 70, 80]), rng.choice([1.5, 2, 2.5, 3, 4, 0.5, 6]), rng.choice([2, 3])
            thing = pick(["train", "car", "bus", "cyclist", "boat"])
            u = pick(["miles", "km"]) ; uh = "mph" if u == "miles" else "km/h"
            d, d2 = C(f"{s}*{t}"), C(f"{s}*{k}*{t}")
            q = pick([f"A {thing} goes {s} {uh} for {t} hours. How far does it go?", f"If a {thing} travels at {s} {uh} for {t} hours, what distance does it cover?"])
            a = f"Distance is speed times time: {s} × {t} = <<{s}*{t}={d}>> {d} {u}."
            f = pick([f"What if it went {'twice' if k == 2 else 'three times'} as fast?", f"And at {'double' if k == 2 else 'triple'} the speed?"])
            fa = f"Then the speed is <<{s}*{k}={C(f'{s}*{k}')}>> {C(f'{s}*{k}')} {uh}, so in {t} hours it goes <<{C(f'{s}*{k}')}*{t}={d2}>> {d2} {u}. {('Twice' if k == 2 else 'Three times')} the speed, {('twice' if k == 2 else 'three times')} the distance."
            return [(q, a), (f, fa)]
        if kind == 1:  # buying several things
            n_, p = rng.randint(2, 12), rng.choice([0.75, 1.25, 2.5, 3, 4.99, 6, 8.5, 12])
            item = pick(["notebooks", "apples", "tickets", "pens", "sandwiches", "comic books"])
            tot = C(f"{n_}*{p}")
            paid = rng.choice([20, 50, 100]) if float(tot) < 20 else 100 if float(tot) < 100 else 200
            q = f"I buy {n_} {item} at ${money(p)} each. How much is that?"
            a = f"{n_} × ${money(p)} = <<{n_}*{p}={tot}>> ${money(tot)}."
            f = f"If I pay with ${paid}, how much change do I get?"
            fa = f"${paid} − ${money(tot)} = <<{paid}-{tot}={C(f'{paid}-{tot}')}>> ${money(C(f'{paid}-{tot}'))} in change."
            return [(q, a), (f, fa)]
        if kind == 2:  # splitting
            tot, k = rng.choice([24, 36, 45, 60, 84, 90, 120, 150]), rng.choice([2, 3, 4, 5, 6])
            q = f"{k} friends split ${tot} evenly. How much does each pay?"
            return [(q, f"Each pays ${tot} ÷ {k} = <<{tot}/{k}={C(f'{tot}/{k}')}>> ${money(C(f'{tot}/{k}'))}.")]
        pct, base = rng.choice([10, 15, 20, 25, 30, 40, 50]), rng.choice([40, 60, 80, 120, 250, 64, 18])
        q = pick([f"A jacket costs ${money(base)} and is {pct}% off. What's the sale price?", f"What is {pct}% of {base}?"])
        if q.startswith("What is"):
            return [(q, f"{pct}% of {base} is {base} × {pct}/100 = <<{base}*{pct}/100={C(f'{base}*{pct}/100')}>> {C(f'{base}*{pct}/100')}.")]
        off = C(f"{base}*{pct}/100")
        return [(q, f"The discount is <<{base}*{pct}/100={off}>> ${money(off)}, so the price is <<{base}-{off}={C(f'{base}-{off}')}>> ${money(C(f'{base}-{off}'))}.")]

    def check_claim():
        a, b = rng.choice([0.1, 0.2, 0.25, 0.5, 1.5, 2, 3, 7, 8, 12, 15, 25]), rng.choice([0.2, 0.3, 0.5, 0.75, 4, 6, 9, 13, 16])
        op = pick(["+", "*", "-"])
        right = C(f"{a}{op}{b}")
        wrong = C(f"{right}+{pick([0.1, 1, 2, 10, -1])}")
        said = right if rng.random() < 0.4 else wrong
        q = pick([f"I think {a} {op} {b} = {said}. Am I right?", f"Is {a} {op} {b} equal to {said}?", f"my friend says {a}{op}{b} is {said}, true?"])
        if said == right:
            return [(q, f"Yes. <<{a}{op}{b}={right}>> {right}, so {said} is correct.")]
        return [(q, pick([f"Not quite. <<{a}{op}{b}={right}>> {right}, not {said}.", f"No, it's <<{a}{op}{b}={right}>> {right}, so {said} is wrong."]))]

    future = ["Who will win the next World Cup?", "Who will win the next Super Bowl?", "What will the stock market do tomorrow?",
              "What are next week's lottery numbers?", "Who will win the next presidential election?", "Will it rain in Paris a month from today?",
              "What will Bitcoin be worth next year?", "Which team will win the NBA finals next season?", "What will my test score be?",
              "Who will win best picture at the next Oscars?", "How many points will my team score on Saturday?"]
    personal = ["What's my name?", "What did I eat for breakfast?", "How old am I?", "What's my dog's name?", "Where do I live?", "What am I thinking right now?"]

    def unknowable():
        if rng.random() < 0.65:
            q = pick(future)
            a = pick(["Nobody can know that yet: it hasn't happened.",
                      "I can't predict that. It depends on things that haven't happened yet, so any name or number I gave would be a guess.",
                      "That's in the future, so I don't know, and neither does anyone else for sure. I'd only be guessing."])
        else:
            q = pick(personal)
            a = pick(["I don't know that: you haven't told me, and I can't see anything about you. If you tell me, I'll remember it in this chat.",
                      "I have no way of knowing that unless you tell me."])
        return [(q, a)]

    def greeting():
        q = pick(["hi", "hello", "hey", "Hi!", "good morning", "yo", "hey wald", "hello there", "sup"])
        a = pick(["Hi! What can I help you with?", "Hey! What's up?", "Hello! What would you like to know?", "Hi there. What are you working on?"])
        convo = [(q, a)]
        if rng.random() < 0.3:
            convo.append((pick(["thanks", "thank you!", "ok thanks"]), pick(["You're welcome!", "Anytime.", "Glad to help."])))
        return convo

    def run(code, lead, tail):  # Wald writes a small program; the output is what run_code really prints
        out = run_code(code)
        return f"{lead}\n[[run]]\n{code}\n[[/run]]\n[[output]]\n{out}\n[[/output]]\n{tail.format(out=out)}"

    words = ["strawberry", "banana", "mississippi", "photosynthesis", "encyclopedia", "committee", "bookkeeper", "parallel", "necessary", "occurrence"]

    def code_task():  # counting, lists and loops: easy to get wrong in your head, exact with a program
        k = rng.randint(0, 6)
        if k == 0:
            w, ch = pick(words), None
            ch = pick(sorted(set(w)))  # tail below has no {out}: the count is known here
            q = pick([f"how many {ch}'s are in {w}?", f"How many times does the letter {ch} appear in \"{w}\"?", f"count the {ch}s in {w}"])
            n = w.count(ch)
            return [(q, run(f'print("{w}".count("{ch}"))', "Let me count with a quick program instead of by eye:", f"There {'is' if n == 1 else 'are'} {n} \"{ch}\" in \"{w}\"."))]
        if k == 1:
            n = pick([20, 30, 50, 100, 200, 500, 1000])
            q = pick([f"how many prime numbers are there below {n}?", f"How many primes are less than {n}?"])
            return [(q, run(f"print(len([x for x in range({n}) if isprime(x)]))", "I'll check every number with a short program:", f"There are {{out}} primes below {n}."))]
        if k == 2:
            n = rng.randint(10, 500)
            q = pick([f"what's the sum of all the numbers from 1 to {n}?", f"Add up every whole number from 1 to {n}."])
            return [(q, run(f"print(sum(range(1, {n} + 1)))", "A quick program adds them all:", f"The sum of 1 to {n} is {{out}}. (That matches the shortcut n(n+1)/2.)"))]
        if k == 3:
            xs = [rng.randint(55, 100) for _ in range(rng.randint(4, 7))]
            q = pick([f"my test scores are {', '.join(map(str, xs))}. what's my average?", f"Average of {', '.join(map(str, xs))}?"])
            convo = [(q, run(f"scores = {xs}\nprint(round(sum(scores) / len(scores), 2))", "Adding them up and dividing by how many there are:", "Your average is {out}."))]
            if rng.random() < 0.6:  # a second step that uses the first result
                goal, n = pick([80, 85, 90]), len(xs)
                need = calc(f"{goal}*{n + 1}-{sum(xs)}")
                follow = pick([f"what do i need on the next test to average {goal}?", f"And what score do I need next time to get a {goal} average?"])
                tail = f" That's more than 100, so a {goal} average isn't possible with one more test." if float(need) > 100 else (" You've already got it covered." if float(need) <= 0 else "")
                convo.append((follow, f"With {n + 1} tests, the total has to be <<{goal}*{n + 1}={calc(f'{goal}*{n + 1}')}>> {calc(f'{goal}*{n + 1}')}. You have {sum(xs)} so far, so you need <<{goal}*{n + 1}-{sum(xs)}={need}>> {need}.{tail}"))
            return convo
        if k == 4:
            w = pick(words + ["racecar", "level", "stats", "planet"])
            q = pick([f"is {w} a palindrome?", f"What's {w} spelled backwards?"])
            return [(q, run(f'w = "{w}"\nprint(w[::-1], w == w[::-1])', "Reversing it with code:", "Backwards it's \"{out}\"." .replace("{out}", w[::-1]) + (" It reads the same both ways, so yes, it's a palindrome." if w == w[::-1] else " That's different, so it's not a palindrome.")))]
        if k == 5:
            n = rng.randint(6, 15)
            q = pick([f"list the first {n} fibonacci numbers", f"What are the first {n} Fibonacci numbers?"])
            return [(q, run(f"a, b = 0, 1\nnums = []\nfor i in range({n}):\n    nums.append(a)\n    a, b = b, a + b\nprint(nums)", "Each number is the sum of the two before it:", "The first " + str(n) + " are {out}."))]
        xs = rng.sample(range(1, 200), rng.randint(5, 9))
        q = pick([f"sort these from smallest to largest: {', '.join(map(str, xs))}", f"put {', '.join(map(str, xs))} in order"])
        return [(q, run(f"print(sorted({xs}))", "Sorting them:", "In order: {out}."))]

    names = ["Sam", "Maya", "Leo", "Ava", "Noah", "Zoe", "Eli", "Nina"]
    facts = [("I have a biology test on Friday", "Has a biology test on Friday", "your biology test on Friday"),
             ("I'm in 9th grade", "Is in 9th grade", "that you're in 9th grade"),
             ("I'm allergic to peanuts", "Is allergic to peanuts", "that you're allergic to peanuts"),
             ("my favorite subject is chemistry", "Favorite subject: chemistry", "that chemistry is your favorite subject"),
             ("I'm learning Spanish", "Is learning Spanish", "that you're learning Spanish"),
             ("I play the piano", "Plays the piano", "that you play the piano")]

    def memory():  # saving a fact, and using one saved in an earlier chat (the Memory head, read but not learned)
        if rng.random() < 0.5:
            if rng.random() < 0.5:
                nm = pick(names)
                q, fact, said = pick([f"my name is {nm}", f"call me {nm}", f"remember my name is {nm}"]), f"Name: {nm}", f"Nice to meet you, {nm}! I'll remember your name."
            else:
                say, fact, about = pick(facts)
                q, said = pick([f"remember that {say}", f"{say}, can you remember that?", f"fyi {say}"]), f"Got it, I'll remember {about}."
            return [(q, f"[[remember: {fact}]] [[saved]] {said}")], None
        nm = pick(names); say, fact, about = pick(facts)
        head = memory_head([f"Name: {nm}", fact])
        q, a = pick([("what's my name?", f"Your name is {nm}."), ("do you remember me?", f"Yes, you're {nm}. You told me {about}."),
                     ("what do you know about me?", f"You told me your name is {nm}, and {about}. That's all I've saved.")])
        return [(q, a)], head

    # owner 2026-12-16 ("give it all the tools"): code runs, several steps in one chat, and memory, besides the maths drills
    kinds = [(arithmetic, 0.22), (word_problem, 0.22), (check_claim, 0.1), (unknowable, 0.1), (greeting, 0.08), (code_task, 0.18), (memory, 0.1)]
    out = []
    while len(out) < n:
        f = rng.choices([k for k, _ in kinds], [w for _, w in kinds])[0]
        convo, head = (f() if f is memory else (f(), None))
        if all(calc(m.split("=")[0]) is not None for _, w in convo for m in re.findall(r"<<([^<>]*)>>", w)) and all(outputs_ok(w) for _, w in convo):
            out.append((convo, head))
    return out
