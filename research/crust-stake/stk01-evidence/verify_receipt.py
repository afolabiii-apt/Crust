#!/usr/bin/env python3
"""
Receipt replay verification for STK-01.

Compares the freshly generated proof.json against the reference proof.json
field by field, excluding timing (seconds).
"""

import json
import sys
import hashlib
import os

REFERENCE_PATH = os.path.join(os.path.dirname(__file__), "..", "stake_model.proof.json")
GENERATED_PATH = os.path.join(os.path.dirname(__file__), "..", "build", "stake_model.proof.json")


def load_json(path):
    with open(path) as f:
        return json.load(f)


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def compare_receipts():
    ref = load_json(REFERENCE_PATH)
    gen = load_json(GENERATED_PATH)

    print("=" * 70)
    print("STK-01 Receipt Replay Verification")
    print("=" * 70)

    # Compare top-level fields (excluding seconds)
    fields_to_compare = [
        "schema", "program", "network", "source_sha256", "elf_sha256",
        "elf_bytes", "toolchain", "bytes", "rules", "limits", "status"
    ]

    all_match = True

    for field in fields_to_compare:
        ref_val = ref.get(field)
        gen_val = gen.get(field)
        match = ref_val == gen_val
        status = "✅ MATCH" if match else "❌ MISMATCH"
        print(f"{status} {field}")
        if not match:
            print(f"  Reference: {json.dumps(ref_val, indent=2)}")
            print(f"  Generated: {json.dumps(gen_val, indent=2)}")
            all_match = False

    # Compare timing separately (expected to differ)
    print(f"\n⏱️  Timing: reference={ref.get('seconds')}s, generated={gen.get('seconds')}s (expected to differ)")

    # Detailed rules comparison
    print("\n" + "-" * 70)
    print("Detailed Rules Comparison:")
    print("-" * 70)

    ref_rules = ref.get("rules", [])
    gen_rules = gen.get("rules", [])

    if len(ref_rules) != len(gen_rules):
        print(f"❌ Rule count mismatch: reference={len(ref_rules)}, generated={len(gen_rules)}")
        all_match = False
    else:
        for i, (r, g) in enumerate(zip(ref_rules, gen_rules)):
            rule_match = r == g
            status = "✅" if rule_match else "❌"
            print(f"{status} Rule {i+1}: {r.get('instruction')} - {r.get('rule')}")
            if not rule_match:
                print(f"  Reference: {json.dumps(r, indent=2)}")
                print(f"  Generated: {json.dumps(g, indent=2)}")
                all_match = False

    print("\n" + "=" * 70)
    if all_match:
        print("✅ RECEIPT REPLAY: ALL FIELDS MATCH (excluding timing)")
    else:
        print("❌ RECEIPT REPLAY: MISMATCHES FOUND")
    print("=" * 70)

    return all_match


if __name__ == "__main__":
    success = compare_receipts()
    sys.exit(0 if success else 1)
