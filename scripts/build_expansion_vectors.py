#!/usr/bin/env python3
"""Writes fixtures/expansion_vectors.json: the copy sizes of spec 2.3.2 section 8 and the expansion limit.

Hand-written cases; the expected values are written out here rather than produced by an SDK, so the file does
not depend on any implementation. Each case is one of:

  {"name", "spec", "text", "options"?, "expected"}             reads to the expected value
  {"name", "spec", "text", "options"?, "error": "expansion"}   fails with the reader's limit error

"options" holds "maxExpansion" (the limit, in the units of rule 8.1). Long texts are given as "text" plus
"repeat": {"line": ..., "count": n}, meaning n more lines, each "\\n" + line; build the text before decoding.

    python3 scripts/build_expansion_vectors.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "fixtures", "expansion_vectors.json")


def ok(name, spec, text, expected, limit=None):
    c = {"name": name, "spec": spec, "text": text}
    if limit is not None:
        c["options"] = {"maxExpansion": limit}
    c["expected"] = expected
    return c


def err(name, spec, text, limit=None, repeat=None):
    c = {"name": name, "spec": spec, "text": text}
    if repeat:
        c["repeat"] = {"line": repeat[0], "count": repeat[1]}
    if limit is not None:
        c["options"] = {"maxExpansion": limit}
    c["error"] = "expansion"
    return c


CASES = [
    # 8.1 constants: the text after '=' once per row that receives it
    ok("constant_at_limit", ["8.1", "8.2"], "@b,a=xyz\n1\n2", [{"b": 1, "a": "xyz"}, {"b": 2, "a": "xyz"}], 6),
    err("constant_over_limit", ["8.1", "8.2"], "@b,a=xyz\n1\n2", 5),
    ok("constant_quoted_counts_its_quotes", ["8.1"], '@b,a="x,y"\n1', [{"b": 1, "a": "x,y"}], 5),
    err("constant_quoted_over", ["8.1"], '@b,a="x,y"\n1', 4),
    ok("constant_object", ["8.1"], "@b,a={k:1}\n1\n2", [{"b": 1, "a": {"k": 1}}, {"b": 2, "a": {"k": 1}}], 10),
    err("constant_object_over", ["8.1"], "@b,a={k:1}\n1\n2", 9),
    ok("constant_in_list_items", ["8.1"], "@items[]{s,t=zz}\n[a;b]", [{"items": [{"s": "a", "t": "zz"}, {"s": "b", "t": "zz"}]}], 4),
    err("constant_in_list_items_over", ["8.1"], "@items[]{s,t=zz}\n[a;b]", 3),
    ok("constant_single_object", ["8.1"], "@=b,a=xy\n1", {"b": 1, "a": "xy"}, 2),
    err("constant_single_object_over", ["8.1"], "@=b,a=xy\n1", 1),
    ok("constant_keyed_map", ["8.1"], "@{}b,a=xy\nk1,1\nk2,2", {"k1": {"b": 1, "a": "xy"}, "k2": {"b": 2, "a": "xy"}}, 4),
    err("constant_keyed_map_over", ["8.1"], "@{}b,a=xy\nk1,1\nk2,2", 3),
    # 8.1 dictionary entries: the entry's text as written in the header
    ok("dictionary", ["8.1"], "@c@red;green\n0\n1\n1", [{"c": "red"}, {"c": "green"}, {"c": "green"}], 13),
    err("dictionary_over", ["8.1"], "@c@red;green\n0\n1\n1", 12),
    ok("dictionary_quoted_entry", ["8.1"], '@c@"a,b";x\n0\n1', [{"c": "a,b"}, {"c": "x"}], 6),
    err("dictionary_quoted_entry_over", ["8.1"], '@c@"a,b";x\n0\n1', 5),
    # 8.1 prefixes and suffixes: both texts for each non-null cell
    ok("prefix_and_suffix", ["8.1"], "@s^AB-$-z\nq\nr\n~", [{"s": "AB-q-z"}, {"s": "AB-r-z"}, {"s": None}], 10),
    err("prefix_and_suffix_over", ["8.1"], "@s^AB-$-z\nq\nr\n~", 9),
    ok("prefix_difference", ["8.1"], "@id^ORD-+\n100\n1", [{"id": "ORD-100"}, {"id": "ORD-101"}], 8),
    err("prefix_difference_over", ["8.1"], "@id^ORD-+\n100\n1", 7),
    # 8.1 the '^' cell: the text of the cell it repeats, quotes included
    ok("ditto", ["8.1"], "@a,b\nhello,1\n^,2\n^,3", [{"a": "hello", "b": 1}, {"a": "hello", "b": 2}, {"a": "hello", "b": 3}], 10),
    err("ditto_over", ["8.1"], "@a,b\nhello,1\n^,2\n^,3", 9),
    ok("ditto_quoted", ["8.1"], '@a,b\n"x,y",1\n^,2', [{"a": "x,y", "b": 1}, {"a": "x,y", "b": 2}], 5),
    err("ditto_quoted_over", ["8.1"], '@a,b\n"x,y",1\n^,2', 4),
    ok("ditto_list", ["8.1"], "@a,b\n[1,2,3],1\n^,2", [{"a": [1, 2, 3], "b": 1}, {"a": [1, 2, 3], "b": 2}], 7),
    err("ditto_list_over", ["8.1"], "@a,b\n[1,2,3],1\n^,2", 6),
    ok("ditto_after_absent_cell", ["8.1"], "@a,b\nhi,1\n,2\n^,3", [{"a": "hi", "b": 1}, {"b": 2}, {"a": "hi", "b": 3}], 2),
    err("ditto_after_absent_cell_over", ["8.1"], "@a,b\nhi,1\n,2\n^,3", 1),
    ok("ditto_in_list_items", ["8.1"], "@items[]{s,n}\n[abc,1;^,2]", [{"items": [{"s": "abc", "n": 1}, {"s": "abc", "n": 2}]}], 3),
    err("ditto_in_list_items_over", ["8.1"], "@items[]{s,n}\n[abc,1;^,2]", 2),
    # 8.1 what is not a copy
    ok("own_cells_cost_nothing", ["8.1"], "@a,b,c+,t+t\nx,\"q\",5,1700000000\ny,[1],1,60", [
        {"a": "x", "b": "q", "c": 5, "t": "2023-11-14T22:13:20Z"},
        {"a": "y", "b": [1], "c": 6, "t": "2023-11-14T22:14:20Z"}], 0),
    ok("null_affix_cell_costs_nothing", ["8.1"], "@s^AB-\n~\n~", [{"s": None}, {"s": None}], 0),
    # 8.2 the default limit (50,000,000)
    err("constant_bomb_default_limit", ["8.2"], "@b,a=" + "x" * 1000, repeat=("1", 50_001)),
    err("ditto_bomb_default_limit", ["8.2"], "@a,b\n" + "x" * 1000 + ",1", repeat=("^,1", 50_001)),
    err("dictionary_bomb_default_limit", ["8.2"], "@c@" + "x" * 1000, repeat=("0", 50_001)),
    err("prefix_bomb_default_limit", ["8.2"], "@s^" + "x" * 1000, repeat=("q", 50_001)),
]


def main():
    names = [c["name"] for c in CASES]
    assert len(names) == len(set(names)), "case names must be unique"
    doc = {
        "note": ("Spec 2.3.2 section 8: values a reader copies from text written once (column constants, dictionary "
                 "entries, prefixes and suffixes, '^' cells) count against the expansion limit. 'options.maxExpansion' "
                 "sets the limit; without it the default of 50,000,000 applies. 'repeat' adds 'count' more lines, each "
                 "a line end followed by 'line'. 'error': 'expansion' means the reader must fail with its limit error. "
                 "Every text is ASCII, so UTF-8 bytes, UTF-16 units and code points count the same."),
        "cases": CASES,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"{len(CASES)} cases -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
