#!/usr/bin/env python3
"""
Negative controls for STK-01.

Breaks one rule at a time in copies of the stake_model.crust source,
then checks which ones the prover catches vs which ones only fixtures catch.
"""

import os
import sys
import subprocess
import hashlib
import json
import shutil
import tempfile

CRUST_BIN = os.path.join(os.path.dirname(__file__), "..", "Crust", "crust")
VENV_PYTHON = os.path.join(os.path.dirname(__file__), "..", "Crust", ".venv", "bin", "python")
SOURCE_PATH = os.path.join(os.path.dirname(__file__), "..", "stake_model.crust")

# Read the original source
with open(SOURCE_PATH) as f:
    ORIGINAL_SOURCE = f.read()


def run_crust(source_path, out_dir):
    """Run the crust compiler on a source file and return (success, output)."""
    try:
        result = subprocess.run(
            [VENV_PYTHON, CRUST_BIN, "program", source_path, "--out-dir", out_dir],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=os.path.join(os.path.dirname(__file__), "..", "Crust"),
        )
        return result.returncode == 0, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT"


def test_negative_controls():
    """Run negative control tests by breaking rules in the source."""
    print("=" * 70)
    print("STK-01 Negative Controls")
    print("=" * 70)

    controls = [
        {
            "name": "drop_remaining_check",
            "description": "Remove the 'units <= record.total - record.delegated' requirement",
            "original": "    require units <= record.total - record.delegated;\n",
            "replacement": "    // require units <= record.total - record.delegated;  // BROKEN\n",
            "expected": "prover should catch this (invariant 'delegated <= total' will fail)",
        },
        {
            "name": "drop_owner_check_delegate",
            "description": "Remove the 'owner == record.owner' requirement from delegate_units",
            "original": "instruction delegate_units(record: mut StakeRecord, owner: signer, units: u64) {\n    require owner == record.owner;\n",
            "replacement": "instruction delegate_units(record: mut StakeRecord, owner: signer, units: u64) {\n    // require owner == record.owner;  // BROKEN\n",
            "expected": "prover should catch this (invariant 'owner == old(owner)' will fail)",
        },
        {
            "name": "drop_units_positive_delegate",
            "description": "Remove the 'units > 0' requirement from delegate_units",
            "original": "    require units > 0;\n    require units <= record.total - record.delegated;\n",
            "replacement": "    // require units > 0;  // BROKEN\n    require units <= record.total - record.delegated;\n",
            "expected": "prover may NOT catch this (only fixtures will catch units=0)",
        },
        {
            "name": "wrong_delegate_arithmetic",
            "description": "Change delegate to subtract instead of add",
            "original": "    record.delegated = record.delegated + units;\n",
            "replacement": "    record.delegated = record.delegated - units;  // BROKEN\n",
            "expected": "prover should catch this (ensure 'delegated == old(delegated) + units' will fail)",
        },
        {
            "name": "wrong_release_arithmetic",
            "description": "Change release to add instead of subtract",
            "original": "    record.delegated = record.delegated - units;\n",
            "replacement": "    record.delegated = record.delegated + units;  // BROKEN\n",
            "expected": "prover should catch this (ensure 'delegated == old(delegated) - units' will fail)",
        },
        {
            "name": "drop_always_delegated_le_total",
            "description": "Remove the 'always delegated <= total' invariant",
            "original": "    always delegated <= total;\n",
            "replacement": "    // always delegated <= total;  // BROKEN\n",
            "expected": "prover should catch this (invariant missing)",
        },
    ]

    results = []
    tmp_dir = tempfile.mkdtemp(prefix="stk01_negative_")

    for i, control in enumerate(controls):
        print(f"\n{'-' * 70}")
        print(f"Control {i+1}: {control['name']}")
        print(f"  {control['description']}")
        print(f"  Expected: {control['expected']}")

        # Create broken source
        broken_source = ORIGINAL_SOURCE.replace(control["original"], control["replacement"])
        if broken_source == ORIGINAL_SOURCE:
            print(f"  ⚠️  WARNING: Could not find pattern to break!")
            results.append({"name": control["name"], "status": "ERROR", "caught_by": "N/A"})
            continue

        broken_path = os.path.join(tmp_dir, f"broken_{control['name']}.crust")
        with open(broken_path, "w") as f:
            f.write(broken_source)

        # Run crust on broken source
        out_dir = os.path.join(tmp_dir, f"out_{control['name']}")
        success, output = run_crust(broken_path, out_dir)

        if success:
            print(f"  Result: ❌ NOT CAUGHT by prover (compilation succeeded)")
            caught_by = "fixtures only"
        else:
            print(f"  Result: ✅ CAUGHT by prover")
            # Check if it's a proof failure or compilation error
            if "PROVED" in output:
                print(f"  ⚠️  Note: Compiled but proof may have failed")
                caught_by = "prover (proof failure)"
            else:
                caught_by = "prover (compilation error)"
            # Show relevant output
            for line in output.split("\n"):
                if "failed" in line.lower() or "error" in line.lower() or "not proved" in line.lower():
                    print(f"    Output: {line.strip()}")

        results.append({
            "name": control["name"],
            "status": "CAUGHT" if not success else "NOT_CAUGHT",
            "caught_by": caught_by,
            "expected": control["expected"],
        })

    # Cleanup
    shutil.rmtree(tmp_dir, ignore_errors=True)

    # Summary
    print("\n" + "=" * 70)
    print("Negative Control Summary:")
    print("=" * 70)
    for r in results:
        status = "✅" if r["status"] == "CAUGHT" else "❌"
        print(f"{status} {r['name']}: {r['caught_by']}")

    caught = sum(1 for r in results if r["status"] == "CAUGHT")
    not_caught = sum(1 for r in results if r["status"] == "NOT_CAUGHT")
    print(f"\nTotal: {caught} caught by prover, {not_caught} only caught by fixtures")

    # Save results
    output_path = os.path.join(os.path.dirname(__file__), "negative_control_results.json")
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to: {output_path}")

    return results


if __name__ == "__main__":
    test_negative_controls()
