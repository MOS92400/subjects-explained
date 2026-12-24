"""Checks the requirements the way a reviewer would, but every time, in a second.

A requirements document is usually reviewed by people reading it. People miss
things. These checks catch the ones that are mechanical.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent

# Words that make a requirement impossible to test. The list comes from the
# standard reviewing checklists, and every one of them has bitten someone.
VAGUE = ["user-friendly", "easy to use", "fast", "quickly", "efficient", "flexible",
         "robust", "improved", "as appropriate", "if needed", "etc", "and so on",
         "state of the art", "intuitive", "seamless", "approximately", "minimal",
         "optimal", "sufficient", "adequate", "support", "handle", "process",
         "reasonable", "where possible", "better", "modern", "simple"]

PRIORITIES = {"must", "should", "could"}


def load(path=None):
    """A small reader for the subset of YAML this file uses, so nothing is installed."""
    text = (path or HERE / "requirements.yaml").read_text()
    root, stack = {}, [(-1, {})]
    stack = [(-2, root)]
    for raw in text.splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        line = raw.strip()
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if line.startswith("- "):
            line = line[2:]
            if not isinstance(parent, list):
                raise ValueError(f"A list item outside a list: {raw!r}")
            if ":" in line and not line.startswith("["):
                item = {}
                parent.append(item)
                stack.append((indent, item))
                parent = item
            else:
                parent.append(value_of(line))
                continue
        if ":" in line:
            key, _, rest = line.partition(":")
            key, rest = key.strip(), rest.strip()
            if rest == "":
                child = []
                parent[key] = child
                stack.append((indent, child))
            else:
                parent[key] = value_of(rest)
    return root


def value_of(text):
    if text.startswith("[") and text.endswith("]"):
        return [v.strip() for v in text[1:-1].split(",") if v.strip()]
    return text


def problems(doc):
    """Every problem found, as (how serious, what it is)."""
    out = []
    reqs = doc["requirements"]
    use_cases = {u["id"]: u for u in doc["use_cases"]}
    actors = {a["id"] for a in doc["actors"]}
    tested = {r for t in doc["tests"] for r in t["covers"]}

    seen = set()
    for r in reqs:
        rid = r["id"]
        if rid in seen:
            out.append(("error", f"{rid} appears twice"))
        seen.add(rid)

        words = r["text"].lower()
        for word in VAGUE:
            if re.search(rf"\b{re.escape(word)}\b", words):
                out.append(("error", f"{rid} uses the vague word \"{word}\": "
                                     "nobody can test it as written"))

        if " shall " not in f" {words} ":
            out.append(("warning", f"{rid} does not say \"shall\": is it a requirement "
                                   "or a wish?"))

        if re.search(r"\band\b.*\band\b", words) or " and also " in words:
            out.append(("warning", f"{rid} may be two requirements in one. "
                                   "Split it so each can pass or fail alone."))

        if r.get("priority") not in PRIORITIES:
            out.append(("error", f"{rid} has no priority from {sorted(PRIORITIES)}"))

        for uc in r.get("use_cases", []):
            if uc not in use_cases:
                out.append(("error", f"{rid} points at {uc}, which does not exist"))
        if not r.get("use_cases"):
            out.append(("error", f"{rid} is not linked to any use case: "
                                 "where did it come from?"))

        if rid not in tested:
            # An unknown priority counts as a must here, so a typo in the priority
            # cannot quietly turn a missing test into a warning.
            serious = "warning" if r.get("priority") in ("should", "could") else "error"
            out.append((serious, f"{rid} has no test"))

    for u in doc["use_cases"]:
        if u["actor"] not in actors:
            out.append(("error", f"{u['id']} is done by {u['actor']}, who is not an actor"))
        if not u.get("when_it_goes_wrong"):
            out.append(("warning", f"{u['id']} lists no case where it goes wrong. "
                                   "Every use case has at least one."))
        if not any(u["id"] in r.get("use_cases", []) for r in reqs):
            out.append(("error", f"{u['id']} has no requirement: it is a story with "
                                 "nothing to build"))

    for t in doc["tests"]:
        for rid in t["covers"]:
            if rid not in seen:
                out.append(("error", f"{t['id']} tests {rid}, which does not exist"))

    return out


def matrix(doc):
    """The traceability matrix: requirement, where it came from, how it is checked."""
    tests = {}
    for t in doc["tests"]:
        for rid in t["covers"]:
            tests.setdefault(rid, []).append(t["id"])
    rows = []
    for r in doc["requirements"]:
        rows.append((r["id"], r.get("kind", ""), r.get("priority", ""),
                     " ".join(r.get("use_cases", [])),
                     " ".join(tests.get(r["id"], [])) or "NONE"))
    return rows


def main():
    doc = load()
    print(doc["project"])
    print(f"{len(doc['actors'])} actors, {len(doc['use_cases'])} use cases, "
          f"{len(doc['requirements'])} requirements, {len(doc['tests'])} tests\n")

    print(f"{'Req':<6}{'Kind':<13}{'Priority':<10}{'From':<10}{'Checked by':<12}")
    for row in matrix(doc):
        print(f"{row[0]:<6}{row[1]:<13}{row[2]:<10}{row[3]:<10}{row[4]:<12}")

    found = problems(doc)
    errors = [p for level, p in found if level == "error"]
    warnings = [p for level, p in found if level == "warning"]
    print(f"\n{len(errors)} errors, {len(warnings)} warnings")
    for p in errors:
        print(f"  ERROR    {p}")
    for p in warnings:
        print(f"  warning  {p}")
    if not found:
        print("  Nothing found. Every requirement is traced, prioritised and tested.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
