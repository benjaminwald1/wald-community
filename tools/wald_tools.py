# ---- Wald's tools: one copy for the trainers (build.mjs puts this file into train_torch.py) and the Mac's server
# (serve.py imports it). The model writes a call; a program writes the result; the result is never learned (TOOL_OUT).
#   <<60*2.5=                       -> 150>>                                calculator
#   [[solve: 2*x + 3 = 11]]          -> [[result: x = 4]]                    equation solver (sympy)
#   [[search: query]]                -> [[results]] [1] title: text ... [[/results]]
#   [[read: https://...]]            -> [[page]] title: text ... [[/page]]   a web page's text (2026-12-16)
#   [[run]] python [[/run]]          -> [[output]] what it printed [[/output]]  a small, safe Python (2026-12-16)
#   [[remember: a fact]]             -> [[saved]]                            the site keeps it for the next chats (2026-12-16)
# Up to MAX_TOOL_STEPS calls in one answer: call, read the result, call again (owner 2026-12-16: "give it all the tools").
import ast, math, re

MAX_TOOL_STEPS = 6
CALC_OPEN = re.compile(r"<<([^<>=\n]{1,80})=$")
CALC_FULL = re.compile(r"(<<[^<>=\n]{1,80}=)([^<>\n]*>>)")
TOOL_CALL = re.compile(r"\[\[(search|solve|read|remember): ([^\[\]\n]{1,300})\]\]$")
RUN_CALL = re.compile(r"\[\[run\]\]\n([\s\S]{1,2000}?)\n\[\[/run\]\]$")
# Spans the tools write (never learned): a calculator result "150>>", and every result block.
TOOL_OUT = re.compile(r"<<[^<>=\n]{1,80}=(?P<out>[^<>\n]*>>)|(?P<block>\s*\[\[result: [^\[\]\n]*\]\]|\s*\[\[(?:not )?saved[^\[\]\n]*\]\]"
                      r"|\s*\[\[results\]\][\s\S]*?\[\[/results\]\]|\s*\[\[page\]\][\s\S]*?\[\[/page\]\]|\s*\[\[output\]\][\s\S]*?\[\[/output\]\])")
SAFE_MATH = re.compile(r"^(?:[0-9a-z+\-*/^().=;, ]|sqrt|pi)*$")


def calc(expr):
    """Wald's calculator: + - * / // % ** ( ) and sqrt(), on plain numbers only (no names, no calls but sqrt). The model writes
    "<<60*2.5=" and the program that runs it adds "150>>", so arithmetic is never left to the model. None if it can't."""
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool): return n.value
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)): v = ev(n.operand); return v if isinstance(n.op, ast.UAdd) else -v
        if isinstance(n, ast.BinOp):
            l, r = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow):
                if abs(r) > 100 or abs(l) > 1e6: raise ValueError("too big")
                return l ** r
            return {ast.Add: lambda: l + r, ast.Sub: lambda: l - r, ast.Mult: lambda: l * r, ast.Div: lambda: l / r,
                    ast.FloorDiv: lambda: l // r, ast.Mod: lambda: l % r}[type(n.op)]()
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "sqrt" and len(n.args) == 1 and not n.keywords:
            return math.sqrt(ev(n.args[0]))
        raise ValueError("not allowed")
    try:
        v = ev(ast.parse(expr.replace("^", "**").replace("×", "*").replace("÷", "/").replace(",", "").strip(), mode="eval"))
        if isinstance(v, complex) or v != v or abs(v) > 1e15: return None
        return str(int(round(v))) if abs(v - round(v)) < 1e-9 else f"{v:.10g}"
    except Exception:
        return None


def solve(text):
    """The equation solver: "2*x + 3 = 11" or "x + y = 5; x - y = 1" -> "x = 4" / "x = 3, y = 2" / "no solution".
    Only numbers, single letters, + - * / ^ ( ) sqrt and pi get through (no names, quotes, dots after letters or
    underscores), so the text the model wrote can't run anything else. None if it can't solve it."""
    try:
        import sympy
    except ImportError:
        return None
    t = text.strip().lower()
    if len(t) > 160 or not SAFE_MATH.match(t) or re.search(r"[a-z]{2,}", re.sub(r"sqrt|pi", "", t)) or re.search(r"[a-z]\.", t):
        return None
    try:
        names = sorted(set(re.findall(r"[a-z]", re.sub(r"sqrt|pi", "", t))))
        syms = {n: sympy.Symbol(n) for n in names}
        loc = {**syms, "sqrt": sympy.sqrt, "pi": sympy.pi}
        eqs = []
        for part in t.split(";"):
            if part.count("=") != 1:
                return None
            l, r = part.split("=")
            eqs.append(sympy.Eq(sympy.sympify(l.replace("^", "**"), locals=loc), sympy.sympify(r.replace("^", "**"), locals=loc)))
        unknowns = [syms[n] for n in names]
        if not unknowns or len(unknowns) > 3:
            return None
        sols = sympy.solve(eqs, unknowns, dict=True)
        if not sols:
            return "no solution"
        real = [x for x in sols if all(v.is_real is not False for v in x.values())]
        if not real:
            return "no real solution"
        sols = real
        fmt = lambda v: str(sympy.nsimplify(v) if v.is_number and not v.is_Integer and len(str(v)) > 30 else v).replace("**", "^")
        return " or ".join(", ".join(f"{k} = {fmt(v)}" for k, v in sorted(sol.items(), key=lambda kv: str(kv[0]))) for sol in sols[:4])
    except Exception:
        return None


# ---- [[run]]: a small Python for counting, lists, loops and maths. It is NOT Python's exec: this walks the code itself and
# only knows numbers, text, True/False/None, lists, tuples and dicts, the functions in FUNCS and the methods in METHODS.
# No imports, no attributes but those methods, no names starting with "_", no def/class/lambda/with/try, so the code can't
# reach files, the network or Python's insides. Limits on steps, sizes and output stop runaway code.
class RunError(Exception):
    pass


class _Stop(Exception):
    def __init__(self, kind):
        self.kind = kind


def _range(*a):
    r = range(*a)
    if len(r) > 100_000: raise RunError("range too long (100,000 at most)")
    return list(r)


def _isprime(n):
    if not isinstance(n, int) or n < 2: return False
    if n > 10 ** 12: raise RunError("number too big for isprime")
    return all(n % d for d in range(2, int(n ** 0.5) + 1))


def _factorial(n):
    if not isinstance(n, int) or n < 0 or n > 500: raise RunError("factorial takes a whole number from 0 to 500")
    return math.factorial(n)


def _sum(xs, start=0):
    if not isinstance(start, (int, float)): raise RunError("sum adds numbers only")
    return sum(xs, start)


FUNCS = {"len": len, "range": _range, "sum": _sum, "min": min, "max": max, "abs": abs, "round": round, "sorted": sorted,
         "int": int, "float": float, "str": str, "bool": bool, "list": list, "tuple": tuple, "dict": dict, "set": lambda *a: sorted(set(*a)),
         "reversed": lambda x: list(reversed(x)), "enumerate": lambda x, s=0: list(enumerate(x, s)), "zip": lambda *a: list(zip(*a)),
         "sqrt": math.sqrt, "floor": math.floor, "ceil": math.ceil, "log": math.log, "log10": math.log10, "exp": math.exp,
         "sin": math.sin, "cos": math.cos, "tan": math.tan, "radians": math.radians, "degrees": math.degrees, "gcd": math.gcd,
         "factorial": _factorial, "isprime": _isprime, "divmod": divmod, "chr": chr, "ord": ord}
CONSTS = {"pi": math.pi, "e": math.e, "True": True, "False": False, "None": None}
METHODS = {list: {"append", "pop", "index", "count", "insert", "remove", "sort", "reverse", "extend", "copy"},
           str: {"upper", "lower", "title", "split", "join", "replace", "strip", "startswith", "endswith", "count", "find", "isdigit", "isalpha"},
           dict: {"get", "keys", "values", "items", "copy"}, tuple: {"index", "count"}}
_BIN = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
        ast.FloorDiv: lambda a, b: a // b, ast.Mod: lambda a, b: a % b, ast.Pow: lambda a, b: a ** b}
_CMP = {ast.Eq: lambda a, b: a == b, ast.NotEq: lambda a, b: a != b, ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b,
        ast.Gt: lambda a, b: a > b, ast.GtE: lambda a, b: a >= b, ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b}


def run_code(code, max_steps=200_000, max_out=1500):
    """Runs the model's code; returns what it printed (or the last line's value), or "Error: ..." if it fails."""
    out, env, steps = [], {}, [0]

    def size_ok(v):
        if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 10 ** 300: raise RunError("number too big")
        if isinstance(v, (str, list, tuple, dict)) and len(v) > 100_000: raise RunError("too much data")
        return v

    def tick():
        steps[0] += 1
        if steps[0] > max_steps: raise RunError("the code ran too long")

    def ev(n):
        tick()
        t = type(n)
        if t is ast.Constant:
            if isinstance(n.value, (int, float, str, bool)) or n.value is None: return n.value
            raise RunError("that kind of value isn't allowed")
        if t is ast.Name:
            if n.id in env: return env[n.id]
            if n.id in CONSTS: return CONSTS[n.id]
            raise RunError(f"name '{n.id}' is not defined")
        if t is ast.BinOp:
            a, b = ev(n.left), ev(n.right)
            if t is ast.BinOp and type(n.op) is ast.Pow and isinstance(b, (int, float)) and abs(b) > 1000: raise RunError("power too big")
            if type(n.op) is ast.Mult and (isinstance(a, (str, list, tuple)) or isinstance(b, (str, list, tuple))):
                seq, k = (a, b) if isinstance(a, (str, list, tuple)) else (b, a)
                if isinstance(k, int) and len(seq) * k > 100_000: raise RunError("too much data")
            if type(n.op) is ast.Add and isinstance(a, (str, list, tuple)) and isinstance(b, (str, list, tuple)) and len(a) + len(b) > 100_000:
                raise RunError("too much data")
            if type(n.op) not in _BIN: raise RunError("that operator isn't allowed")
            return size_ok(_BIN[type(n.op)](a, b))
        if t is ast.UnaryOp:
            v = ev(n.operand)
            return {ast.USub: lambda: -v, ast.UAdd: lambda: +v, ast.Not: lambda: not v}.get(type(n.op), lambda: (_ for _ in ()).throw(RunError("not allowed")))()
        if t is ast.BoolOp:
            if type(n.op) is ast.And:
                v = True
                for x in n.values:
                    v = ev(x)
                    if not v: return v
                return v
            v = False
            for x in n.values:
                v = ev(x)
                if v: return v
            return v
        if t is ast.Compare:
            left = ev(n.left)
            for op, right in zip(n.ops, n.comparators):
                r = ev(right)
                if type(op) not in _CMP: raise RunError("that comparison isn't allowed")
                if not _CMP[type(op)](left, r): return False
                left = r
            return True
        if t is ast.IfExp: return ev(n.body) if ev(n.test) else ev(n.orelse)
        if t is ast.List: return size_ok([ev(x) for x in n.elts])
        if t is ast.Tuple: return tuple(ev(x) for x in n.elts)
        if t is ast.Dict: return {ev(k): ev(v) for k, v in zip(n.keys, n.values)}
        if t is ast.Subscript:
            v = ev(n.value)
            if type(n.slice) is ast.Slice:
                s = n.slice
                return v[slice(ev(s.lower) if s.lower else None, ev(s.upper) if s.upper else None, ev(s.step) if s.step else None)]
            return v[ev(n.slice)]
        if t is ast.JoinedStr:
            return "".join(str(ev(x.value)) if type(x) is ast.FormattedValue and x.format_spec is None else
                           format(ev(x.value), ev(x.format_spec)) if type(x) is ast.FormattedValue else str(x.value) for x in n.values)
        if t is ast.ListComp:
            res = []
            def gen(i):
                if i == len(n.generators):
                    res.append(ev(n.elt)); size_ok(res); return
                g = n.generators[i]
                for item in ev(g.iter):
                    tick(); assign(g.target, item)
                    if all(ev(c) for c in g.ifs): gen(i + 1)
            gen(0)
            return res
        if t is ast.Call:
            args = [ev(a) for a in n.args]
            kw = {k.arg: ev(k.value) for k in n.keywords if k.arg}
            if type(n.func) is ast.Name:
                if n.func.id == "print":
                    out.append(str(kw.get("sep", " ")).join(str(a) for a in args) + str(kw.get("end", "\n")))
                    if sum(map(len, out)) > max_out * 4: raise RunError("too much output")
                    return None
                if n.func.id in FUNCS and n.func.id not in env:
                    if "key" in kw: raise RunError("key= isn't allowed")
                    return size_ok(FUNCS[n.func.id](*args, **kw))
                raise RunError(f"function '{n.func.id}' isn't available")
            if type(n.func) is ast.Attribute:
                obj, name = ev(n.func.value), n.func.attr
                if name.startswith("_") or name not in METHODS.get(type(obj), ()): raise RunError(f"'.{name}' isn't allowed")
                if name == "join" and sum(len(str(x)) for x in (args[0] if args else ())) + len(obj) * len(args[0] if args else ()) > 100_000:
                    raise RunError("too much data")
                if name == "replace" and len(args) >= 2 and isinstance(args[0], str) and isinstance(args[1], str) and \
                        len(obj) + (obj.count(args[0]) if args[0] else len(obj) + 1) * len(args[1]) > 100_000:
                    raise RunError("too much data")
                return size_ok(getattr(obj, name)(*args, **kw))
            raise RunError("that call isn't allowed")
        raise RunError(f"{t.__name__} isn't allowed")

    def assign(target, v):
        if type(target) is ast.Name:
            if target.id.startswith("_") or target.id in ("print",): raise RunError("that name can't be used")
            env[target.id] = v
        elif type(target) in (ast.Tuple, ast.List):
            v = list(v)
            if len(v) != len(target.elts): raise RunError("wrong number of values to unpack")
            for t2, x in zip(target.elts, v): assign(t2, x)
        elif type(target) is ast.Subscript:
            obj = ev(target.value)
            if not isinstance(obj, (list, dict)): raise RunError("can only change items of a list or dict")
            obj[ev(target.slice)] = v
        else:
            raise RunError("can't assign to that")

    def run(body):
        last = None
        for s in body:
            tick()
            t = type(s)
            last = None
            if t is ast.Expr: last = ev(s.value)
            elif t is ast.Assign:
                v = ev(s.value)
                for tg in s.targets: assign(tg, v)
            elif t is ast.AugAssign:
                cur = ev(ast.Name(id=s.target.id, ctx=ast.Load())) if type(s.target) is ast.Name else ev(s.target)
                if type(s.op) not in _BIN: raise RunError("that operator isn't allowed")
                assign(s.target, size_ok(_BIN[type(s.op)](cur, ev(s.value))))
            elif t is ast.If: run(s.body if ev(s.test) else s.orelse)
            elif t is ast.For:
                for item in ev(s.iter):
                    tick(); assign(s.target, item)
                    try: run(s.body)
                    except _Stop as x:
                        if x.kind == "break": break
                else: run(s.orelse)
            elif t is ast.While:
                while ev(s.test):
                    try: run(s.body)
                    except _Stop as x:
                        if x.kind == "break": break
            elif t is ast.Break: raise _Stop("break")
            elif t is ast.Continue: raise _Stop("continue")
            elif t is ast.Pass: pass
            else: raise RunError(f"{t.__name__} isn't allowed (no imports, def, class, lambda, try or with)")
        return last

    try:
        tree = ast.parse(code)
        last = run(tree.body)
        text = "".join(out)
        if not text and last is not None: text = repr(last)
        text = text.rstrip("\n") or "(no output)"
    except _Stop:
        text = "Error: break or continue outside a loop"
    except RunError as e:
        text = f"Error: {e}"
    except SyntaxError as e:
        text = f"Error: syntax error on line {e.lineno}"
    except RecursionError:
        text = "Error: the code is nested too deeply"
    except Exception as e:  # ZeroDivisionError, IndexError, TypeError... as Python would say them
        text = f"Error: {type(e).__name__}: {e}"
    return text[:max_out] + (" ... (cut)" if len(text) > max_out else "")


def page_text(html, limit=2500):
    """A web page's readable text: title plus body, without scripts, styles, tags or extra spaces."""
    import html as H
    title = re.search(r"<title[^>]*>([\s\S]*?)</title>", html, re.I)
    body = re.sub(r"<(script|style|noscript|svg|head|nav|footer)[\s\S]*?</\1>", " ", html, flags=re.I)
    body = re.sub(r"<(br|p|div|li|h[1-6]|tr)[^>]*>", "\n", body, flags=re.I)
    body = H.unescape(re.sub(r"<[^>]+>", " ", body))
    body = re.sub(r"[ \t\r\f\v]+", " ", body)
    body = re.sub(r"\n\s*\n+", "\n", body).strip()
    t = H.unescape(title.group(1)).strip() if title else ""
    return (t + ": " if t else "") + body[:limit]


def tool_result(kind, arg, search=None, read=None):
    """The text the tool writes after a call. search(q) -> [{"title", "text"}]; read(url) -> page text; both may be None."""
    if kind == "calc":
        r = calc(arg)
        return (r if r is not None else "?") + ">>"
    if kind == "solve":
        r = solve(arg)
        return f" [[result: {r if r is not None else 'the solver could not read that'}]]"
    if kind == "remember":
        return " [[saved]]"
    if kind == "run":
        return f"\n[[output]]\n{run_code(arg)}\n[[/output]]\n"
    if kind == "read":
        if not re.match(r"^https?://[^\s/$.?#].[^\s]*$", arg.strip()):
            body = "(that isn't a web address)"
        else:
            body = (read(arg.strip()) if read else None) or "(the page couldn't be read)"
        return f"\n[[page]]\n{body}\n[[/page]]\n"
    res = (search(arg) if search else None) or []
    body = "\n".join(f"[{k + 1}] {x['title']}: {x['text']}" for k, x in enumerate(res)) or "(no results)"
    return f"\n[[results]]\n{body}\n[[/results]]\n"


def pending_call(text):
    """The tool call an answer just ended with, as (kind, argument), else None."""
    m = CALC_OPEN.search(text[-90:])
    if m:
        return "calc", m.group(1)
    m = RUN_CALL.search(text[-2100:])
    if m:
        return "run", m.group(1)
    m = TOOL_CALL.search(text[-320:])
    if m:
        return m.group(1), m.group(2)
    return None


def memory_head(facts):
    """What the person asked Wald to remember, put in front of the chat (read, never learned), like search sources."""
    facts = [str(f).strip()[:200] for f in facts if str(f).strip()][:30]
    return "Memory (what this person asked Wald to remember):\n" + "\n".join(f"- {f}" for f in facts) + "\n\n" if facts else ""


RUN_DONE = re.compile(r"\[\[run\]\]\n([\s\S]{1,2000}?)\n\[\[/run\]\]\n\[\[output\]\]\n([\s\S]*?)\n\[\[/output\]\]")


def outputs_ok(text):
    """Every [[run]] block in a written answer has the output the code really gives (teacher chats are checked with it)."""
    runs = text.count("[[run]]")
    done = RUN_DONE.findall(text)
    return len(done) == runs and all(run_code(code) == out.strip() for code, out in done)
