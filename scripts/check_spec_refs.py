#!/usr/bin/env python3
"""Check that every rule in SPEC_2.1.md cites evidence that really tests it.

A rule is a paragraph that starts with its number ("3.2." or "7.3.1."). Each rule needs at least one citation:

  [vector: fixtures/file.json#case]  the case must exist and list the rule's number in its "spec" field, so
                                     the vector claims to test that rule; the fixtures run in every SDK
  [test: path::name]                 a test in an implementation repository: the file must exist and contain
                                     the test's name (checked when --root points at a checkout that has it)

Every fixture file must also be valid JSON, and a normative word (MUST, SHOULD, MAY...) outside a numbered
rule is an error, so no requirement escapes these checks.

Usage:
    python3 scripts/check_spec_refs.py                      # in this repository: fixtures and vectors
    python3 spec/scripts/check_spec_refs.py --root .        # in the jdogo repository: tests as well
"""
import argparse
import glob
import json
import os
import re
import sys

SPEC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULE_RE = re.compile(r"^(\d+(?:\.\d+)+)\.\s", re.M)
VECTOR_RE = re.compile(r"\[vector:\s*([^#\]]+)#([^\]]+)\]")
TEST_RE = re.compile(r"\[test:\s*([^:\]]+)::([^\]]+)\]")


def cases(path, cache={}):
    if path not in cache:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        found = {}

        def walk(x):
            if isinstance(x, dict):
                if "name" in x and isinstance(x["name"], str):
                    found[x["name"]] = x
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(data)
        cache[path] = found
    return cache[path]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--spec", default=os.path.join(SPEC_DIR, "SPEC_2.1.md"), help="the spec file to check")
    ap.add_argument("--root", help="a checkout of the jdogo repository (with its SDK submodules): also check [test:] citations")
    args = ap.parse_args(argv)

    problems = []
    for f in sorted(glob.glob(os.path.join(SPEC_DIR, "fixtures", "*.json"))):
        try:
            with open(f, encoding="utf-8") as fh:
                json.load(fh)
        except ValueError as e:
            problems.append(f"{os.path.relpath(f, SPEC_DIR)}: not valid JSON ({e})")

    spec_path = os.path.abspath(args.spec)
    spec = open(spec_path, encoding="utf-8").read()
    base = os.path.dirname(spec_path)
    starts = [(m.start(), m.group(1)) for m in RULE_RE.finditer(spec)]
    rules, citations, tests_skipped = 0, 0, 0
    for i, (pos, num) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(spec)
        nxt = spec.find("\n\n", pos)
        para = spec[pos:nxt if nxt != -1 and nxt < end else end]
        rules += 1
        vecs, tests = VECTOR_RE.findall(para), TEST_RE.findall(para)
        if not vecs and not tests:
            problems.append(f"{num}: no citation")
        for path, case in vecs:
            citations += 1
            path, case = path.strip(), case.strip()
            full = os.path.join(base, path)
            if not os.path.exists(full):
                problems.append(f"{num}: vector file {path} does not exist")
                continue
            c = cases(full).get(case)
            if c is None:
                problems.append(f"{num}: {path}#{case} does not exist")
            elif num not in (c.get("spec") or []):
                problems.append(f"{num}: {path}#{case} is not tagged with this rule (its \"spec\" is {c.get('spec')})")
        for path, name in tests:
            citations += 1
            if not args.root:
                tests_skipped += 1
                continue
            full = os.path.join(args.root, path.strip())
            if not os.path.exists(full):
                problems.append(f"{num}: test file {path} does not exist")
            elif not re.search(r"\b" + re.escape(name.strip()) + r"\b", open(full, encoding="utf-8").read()):
                problems.append(f"{num}: {path} has no test named {name}")

    # A requirement written outside a numbered rule would escape the checks above
    rule_spans = []
    for pos, _num in starts:
        nxt = spec.find("\n\n", pos)
        rule_spans.append((pos, nxt if nxt != -1 else len(spec)))
    for m in re.finditer(r"\b(MUST|SHOULD|MAY|REQUIRED|SHALL)\b", spec):
        if any(a <= m.start() < b for a, b in rule_spans):
            continue
        line = spec[spec.rfind("\n", 0, m.start()) + 1: spec.find("\n", m.start())]
        if "RFC 2119" in line:
            continue
        problems.append(f"normative '{m.group(1)}' outside a numbered rule: {line.strip()[:80]}")

    print(f"{rules} rules, {citations} citations" + (f" ({tests_skipped} test citations not checked: pass --root)" if tests_skipped else ""))
    for p in problems:
        print("  " + p)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
