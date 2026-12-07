#!/usr/bin/env python3
"""Write fixtures/api_vectors.json: what the public 3.0 calls `encode` and `decode` do, in every SDK.

The other fixtures test the codec underneath; these test the stable calls users make, so a rename, a
wrong default or a different error class shows up as a failing vector. Generated with the Python SDK
(the reference writer); every other SDK must match byte for byte.

    python3 scripts/build_api_vectors.py --sdk ../jdogo-python      # write the file
    python3 scripts/build_api_vectors.py --sdk ../jdogo-python --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "fixtures" / "api_vectors.json"


def deep(n: int):
    v = 1
    for _ in range(n):
        v = [v]
    return v


ROWS = [{"id": 1001 + i, "city": ["Berlin", "Cairo", "Lima"][i % 3], "qty": i * 2, "note": None if i % 2 else "ok"}
        for i in range(5)]
TIMES = [{"id": i, "at": f"2026-11-01T08:0{i}:00Z"} for i in range(4)]

ENCODE_VALUES = [
    ("table", ROWS),
    ("nested_object", {"order": {"id": 7, "lines": [{"sku": "A-1", "qty": 2}, {"sku": "B-7", "qty": 1}]}, "paid": True}),
    ("scalars_list", [0, -1.5, 1e21, "text", "@at", "", True, False, None]),
    ("empty_list", []),
    ("empty_object", {}),
    ("string", "hello, world"),
    ("string_like_marker", "!JDOGO/2 @doc"),
    ("number", 42),
    ("null", None),
    ("sparse_rows", [{"a": 1}, {"b": 2}, {"a": 3, "b": 4}]),
    ("timestamps", TIMES),
    # Integers of any size keep every digit in every mode, in a list and in table rows. Whole floats (50.0, -0.0)
    # are not here: JavaScript has no float distinct from the integer, so they cannot be the same in every SDK.
    ("big_integers", [123456789012345678901234567890, -9007199254740993, 1000000000000000, 1.5, 1e-07, 0.1]),
    ("big_integer_rows", [{"id": 9007199254740993 + i, "score": [0.25, 1.5, 7][i % 3], "big": 10 ** 30 + i} for i in range(4)]),
]

DECODE_TEXTS = [
    ("empty_text", ""),
    ("whitespace_only", "   \n"),
    ("bom_only", "﻿"),
    ("null_word", "null"),
    ("tilde_null", "~"),
    ("bare_header_v1", "@"),
    ("empty_list", "[]"),
    ("empty_object", "{}"),
    ("json_string", "\"x\""),
    ("bare_word", "abc"),
    ("json_object", "{\"a\":[1,2,{\"b\":null}]}"),
    ("v1_pipe_rows", "@a,b\n1|x\n2|y"),
    ("typed_doc", "!JDOGO/2 @doc\n@id,name\n1,Ana"),
    ("typed_null", "!JDOGO/2 @mode TYPED\nnull"),
]

DECODE_ERRORS = [
    ("unclosed_object", "{bad", "decode"),
    ("number_overflow", "1e400", "decode"),
    ("trailing_comma", "[1,]", "decode"),
    ("too_deep", "[" * 65 + "1" + "]" * 65, "limit"),
]


def build(jdogo) -> dict:
    enc = []
    for name, value in ENCODE_VALUES:
        for mode in ("compact", "readable", "typed"):
            enc.append({"name": f"{name}_{mode}", "value": value, "mode": mode, "timeDeltas": False,
                        "expected": jdogo.encode(value, mode=mode)})
    enc.append({"name": "timestamps_time_deltas", "value": TIMES, "mode": "compact", "timeDeltas": True,
                "expected": jdogo.encode(TIMES, time_deltas=True)})
    for item in enc:
        assert jdogo.decode(item["expected"]) == item["value"], item["name"]  # every write reads back
    texts = DECODE_TEXTS + [("time_column", jdogo.encode(TIMES, time_deltas=True))]
    dec = [{"name": n, "text": t, "expected": jdogo.decode(t)} for n, t in texts]
    errs = []
    for n, t, kind in DECODE_ERRORS:
        try:
            jdogo.decode(t)
            raise SystemExit(f"{n}: expected an error")
        except jdogo.LimitError:
            got = "limit"
        except jdogo.DecodeError:
            got = "decode"
        assert got == kind, (n, got)
        errs.append({"name": n, "text": t, "error": kind})
    enc_errs = [
        # The value is 65 lists around 1; written as "nest" so the fixture file stays readable by every reader.
        {"name": "too_deep", "nest": 65, "mode": "compact", "timeDeltas": False, "error": "limit"},
        {"name": "time_deltas_need_compact", "value": TIMES, "mode": "readable", "timeDeltas": True, "error": "argument"},
        {"name": "unknown_mode", "value": [1], "mode": "v1", "timeDeltas": False, "error": "argument"},
    ]
    try:
        jdogo.encode(deep(65))
        raise SystemExit("too_deep: expected LimitError")
    except jdogo.LimitError:
        pass
    return {
        "note": ("The public 3.0 calls, the same in every SDK. encode(value, mode, timeDeltas) must return 'expected' "
                 "byte for byte; decode(text) must return 'expected'. Errors: 'decode' is the SDK's invalid-text error "
                 "(Python/TypeScript DecodeError, Java JDogoDeserializationException), 'limit' its safety-limit error "
                 "(LimitError, SecurityLimitExceededException), 'argument' its invalid-argument error (ValueError, Error, "
                 "IllegalArgumentException). Both decode and limit errors are the SDK's base JDogo error. "
                 "An encodeErrors case with 'nest': n instead of 'value' means n lists around 1 ([[...[1]...]]). "
                 "Generated by scripts/build_api_vectors.py with the Python SDK."),
        "encode": enc,
        "encodeErrors": enc_errs,
        "decode": dec,
        "decodeErrors": errs,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sdk", required=True, type=Path, help="a jdogo-python checkout at 3.0 or later")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    sys.path.insert(0, str(args.sdk.resolve()))
    import jdogo  # noqa: E402
    text = json.dumps(build(jdogo), indent=1, ensure_ascii=False) + "\n"
    if args.check:
        if OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT.name} is out of date: run without --check")
            return 1
        print(f"{OUT.name} is up to date")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
