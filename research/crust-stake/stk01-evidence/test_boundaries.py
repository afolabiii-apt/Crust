#!/usr/bin/env python3
"""
Boundary fixture tests for the Crust stake_model.

Tests the independent Python oracle against expected behaviors,
covering all boundary conditions specified in STK-01.

Each test case returns:
  - action: which instruction was called
  - inputs: the arguments
  - expected_state: expected resulting state (or None on error)
  - expected_error: expected error code (or None on success)
  - description: human-readable description
"""

import sys
import os
import hashlib
import json
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Any

# Add fixtures dir to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stake_model import StakeRecord, open_record, delegate_units, release_units, ErrorCodes


@dataclass
class TestCase:
    name: str
    action: str  # "open", "delegate", "release"
    inputs: Dict[str, Any]
    expected_state: Optional[Dict[str, Any]]
    expected_error: Optional[int]
    description: str


def generate_boundary_fixtures() -> List[TestCase]:
    """Generate all boundary test cases for STK-01."""
    cases = []
    owner = 12345
    wrong_owner = 99999

    # ============================================================
    # 1. UNITS boundary (delegate/release)
    # ============================================================

    # units = 0 (should fail with 6001/6004)
    cases.append(TestCase(
        name="delegate_units_zero",
        action="delegate",
        inputs={"owner": owner, "total": 100, "delegated": 0, "units": 0},
        expected_state={"owner": owner, "total": 100, "delegated": 0},
        expected_error=ErrorCodes.UNITS_NOT_POSITIVE_DELEGATE,
        description="delegate with units=0 should fail (error 6001)",
    ))

    cases.append(TestCase(
        name="release_units_zero",
        action="release",
        inputs={"owner": owner, "total": 100, "delegated": 50, "units": 0},
        expected_state={"owner": owner, "total": 100, "delegated": 50},
        expected_error=ErrorCodes.UNITS_NOT_POSITIVE_RELEASE,
        description="release with units=0 should fail (error 6004)",
    ))

    # units = 1 (should succeed)
    cases.append(TestCase(
        name="delegate_units_one",
        action="delegate",
        inputs={"owner": owner, "total": 100, "delegated": 0, "units": 1},
        expected_state={"owner": owner, "total": 100, "delegated": 1},
        expected_error=None,
        description="delegate with units=1 should succeed",
    ))

    cases.append(TestCase(
        name="release_units_one",
        action="release",
        inputs={"owner": owner, "total": 100, "delegated": 50, "units": 1},
        expected_state={"owner": owner, "total": 100, "delegated": 49},
        expected_error=None,
        description="release with units=1 should succeed",
    ))

    # units = exact remaining amount (should succeed)
    cases.append(TestCase(
        name="delegate_units_exact_remaining",
        action="delegate",
        inputs={"owner": owner, "total": 100, "delegated": 60, "units": 40},
        expected_state={"owner": owner, "total": 100, "delegated": 100},
        expected_error=None,
        description="delegate with units = total - delegated (exact remaining) should succeed",
    ))

    cases.append(TestCase(
        name="release_units_exact_delegated",
        action="release",
        inputs={"owner": owner, "total": 100, "delegated": 50, "units": 50},
        expected_state={"owner": owner, "total": 100, "delegated": 0},
        expected_error=None,
        description="release with units = delegated (exact) should succeed",
    ))

    # units = one more than remaining (should fail)
    cases.append(TestCase(
        name="delegate_units_over_remaining",
        action="delegate",
        inputs={"owner": owner, "total": 100, "delegated": 60, "units": 41},
        expected_state={"owner": owner, "total": 100, "delegated": 60},
        expected_error=ErrorCodes.EXCEEDS_REMAINING,
        description="delegate with units = remaining + 1 should fail (error 6002)",
    ))

    cases.append(TestCase(
        name="release_units_over_delegated",
        action="release",
        inputs={"owner": owner, "total": 100, "delegated": 50, "units": 51},
        expected_state={"owner": owner, "total": 100, "delegated": 50},
        expected_error=ErrorCodes.EXCEEDS_DELEGATED,
        description="release with units = delegated + 1 should fail (error 6005)",
    ))

    # ============================================================
    # 2. TOTAL boundary
    # ============================================================

    # total = 0
    cases.append(TestCase(
        name="open_total_zero",
        action="open",
        inputs={"owner": owner, "total": 0},
        expected_state={"owner": owner, "total": 0, "delegated": 0},
        expected_error=None,
        description="open with total=0 should succeed (delegated=0)",
    ))

    # total = 0, then delegate should fail (no remaining)
    cases.append(TestCase(
        name="delegate_after_total_zero",
        action="delegate",
        inputs={"owner": owner, "total": 0, "delegated": 0, "units": 1},
        expected_state={"owner": owner, "total": 0, "delegated": 0},
        expected_error=ErrorCodes.EXCEEDS_REMAINING,
        description="delegate after total=0 should fail (no remaining)",
    ))

    # total = 1
    cases.append(TestCase(
        name="open_total_one",
        action="open",
        inputs={"owner": owner, "total": 1},
        expected_state={"owner": owner, "total": 1, "delegated": 0},
        expected_error=None,
        description="open with total=1 should succeed",
    ))

    # total = u64::MAX
    U64_MAX = 2**64 - 1
    cases.append(TestCase(
        name="open_total_u64_max",
        action="open",
        inputs={"owner": owner, "total": U64_MAX},
        expected_state={"owner": owner, "total": U64_MAX, "delegated": 0},
        expected_error=None,
        description="open with total=u64::MAX should succeed",
    ))

    # delegate full u64::MAX
    cases.append(TestCase(
        name="delegate_full_u64_max",
        action="delegate",
        inputs={"owner": owner, "total": U64_MAX, "delegated": 0, "units": U64_MAX},
        expected_state={"owner": owner, "total": U64_MAX, "delegated": U64_MAX},
        expected_error=None,
        description="delegate full u64::MAX should succeed",
    ))

    # delegate u64::MAX + 1 (would overflow, but Python handles big ints)
    # In the actual Crust model, this would be caught by the require check
    # since units > total - delegated = u64::MAX - 0 = u64::MAX
    cases.append(TestCase(
        name="delegate_u64_max_plus_one",
        action="delegate",
        inputs={"owner": owner, "total": U64_MAX, "delegated": 0, "units": U64_MAX + 1},
        expected_state={"owner": owner, "total": U64_MAX, "delegated": 0},
        expected_error=ErrorCodes.EXCEEDS_REMAINING,
        description="delegate u64::MAX+1 should fail (exceeds remaining)",
    ))

    # ============================================================
    # 3. DELEGATE then RELEASE back to zero
    # ============================================================

    cases.append(TestCase(
        name="delegate_then_release_zero",
        action="delegate",
        inputs={"owner": owner, "total": 100, "delegated": 0, "units": 75},
        expected_state={"owner": owner, "total": 100, "delegated": 75},
        expected_error=None,
        description="delegate 75 units (step 1 of round-trip)",
    ))

    cases.append(TestCase(
        name="release_back_to_zero",
        action="release",
        inputs={"owner": owner, "total": 100, "delegated": 75, "units": 75},
        expected_state={"owner": owner, "total": 100, "delegated": 0},
        expected_error=None,
        description="release all 75 units back to zero (step 2 of round-trip)",
    ))

    # ============================================================
    # 4. WRONG OWNER
    # ============================================================

    cases.append(TestCase(
        name="delegate_wrong_owner",
        action="delegate",
        inputs={"record_owner": owner, "caller_owner": wrong_owner, "total": 100, "delegated": 0, "units": 10},
        expected_state={"owner": owner, "total": 100, "delegated": 0},
        expected_error=ErrorCodes.OWNER_MISMATCH,
        description="delegate with wrong owner should fail (error 6000)",
    ))

    cases.append(TestCase(
        name="release_wrong_owner",
        action="release",
        inputs={"record_owner": owner, "caller_owner": wrong_owner, "total": 100, "delegated": 50, "units": 10},
        expected_state={"owner": owner, "total": 100, "delegated": 50},
        expected_error=ErrorCodes.OWNER_MISMATCH_RELEASE,
        description="release with wrong owner should fail (error 6003)",
    ))

    # ============================================================
    # 5. FIXED-SEED RANDOM SEQUENCES
    # ============================================================

    # Generate deterministic random sequences
    import random
    rng = random.Random(42)  # fixed seed

    for seq_idx in range(5):
        seq_cases = []
        total = rng.randint(1, 1000)
        delegated = 0
        owner_val = owner

        for step in range(10):
            action = rng.choice(["delegate", "release"])
            units = rng.randint(0, total + 10)  # include out-of-range values

            if action == "delegate":
                remaining = total - delegated
                if units > 0 and units <= remaining:
                    expected_delegated = delegated + units
                    expected_error = None
                else:
                    expected_delegated = delegated
                    if units <= 0:
                        expected_error = ErrorCodes.UNITS_NOT_POSITIVE_DELEGATE
                    else:
                        expected_error = ErrorCodes.EXCEEDS_REMAINING
            else:  # release
                if units > 0 and units <= delegated:
                    expected_delegated = delegated - units
                    expected_error = None
                else:
                    expected_delegated = delegated
                    if units <= 0:
                        expected_error = ErrorCodes.UNITS_NOT_POSITIVE_RELEASE
                    else:
                        expected_error = ErrorCodes.EXCEEDS_DELEGATED

            cases.append(TestCase(
                name=f"random_seq_{seq_idx}_step_{step}",
                action=action,
                inputs={"owner": owner_val, "total": total, "delegated": delegated, "units": units},
                expected_state={"owner": owner_val, "total": total, "delegated": expected_delegated},
                expected_error=expected_error,
                description=f"Random sequence {seq_idx}, step {step}: {action} {units} units",
            ))

            # Update state for next step
            delegated = expected_delegated

    return cases


def run_fixtures():
    """Run all boundary fixtures against the Python oracle."""
    cases = generate_boundary_fixtures()
    results = []
    passed = 0
    failed = 0

    print("=" * 70)
    print("STK-01 Boundary Fixture Tests")
    print("=" * 70)
    print(f"Total test cases: {len(cases)}")
    print("-" * 70)

    for tc in cases:
        # Set up initial state
        if tc.action == "open":
            record, error = open_record(tc.inputs["owner"], tc.inputs["total"])
        elif tc.action == "delegate":
            # Handle wrong-owner case where record_owner and caller_owner differ
            record_owner = tc.inputs.get("record_owner", tc.inputs.get("owner", 0))
            caller_owner = tc.inputs.get("caller_owner", tc.inputs.get("owner", 0))
            record_in = StakeRecord(
                owner=record_owner,
                total=tc.inputs["total"],
                delegated=tc.inputs["delegated"],
            )
            record, error = delegate_units(record_in, caller_owner, tc.inputs["units"])
        elif tc.action == "release":
            record_owner = tc.inputs.get("record_owner", tc.inputs.get("owner", 0))
            caller_owner = tc.inputs.get("caller_owner", tc.inputs.get("owner", 0))
            record_in = StakeRecord(
                owner=record_owner,
                total=tc.inputs["total"],
                delegated=tc.inputs["delegated"],
            )
            record, error = release_units(record_in, caller_owner, tc.inputs["units"])
        else:
            raise ValueError(f"Unknown action: {tc.action}")

        # Check results
        if error is not None:
            # On error, state should be unchanged (original state preserved)
            if tc.action == "open":
                actual_state = None
            else:
                record_owner = tc.inputs.get("record_owner", tc.inputs.get("owner", 0))
                actual_state = {
                    "owner": record_owner,
                    "total": tc.inputs["total"],
                    "delegated": tc.inputs["delegated"],
                }
            actual_error = error
        else:
            actual_state = {
                "owner": record.owner,
                "total": record.total,
                "delegated": record.delegated,
            }
            actual_error = None

        # Compare
        if tc.action == "open":
            state_match = (actual_state == tc.expected_state)
        else:
            state_match = (actual_state == tc.expected_state)
        error_match = (actual_error == tc.expected_error)

        if state_match and error_match:
            status = "✅ PASS"
            passed += 1
        else:
            status = "❌ FAIL"
            failed += 1

        print(f"{status} {tc.name}: {tc.description}")
        if not state_match:
            print(f"     Expected state: {tc.expected_state}")
            print(f"     Actual state:   {actual_state}")
        if not error_match:
            print(f"     Expected error: {tc.expected_error}")
            print(f"     Actual error:   {actual_error}")

        results.append({
            "name": tc.name,
            "action": tc.action,
            "inputs": tc.inputs,
            "expected_state": tc.expected_state,
            "expected_error": tc.expected_error,
            "actual_state": actual_state,
            "actual_error": actual_error,
            "passed": state_match and error_match,
            "description": tc.description,
        })

    print("-" * 70)
    print(f"Results: {passed} passed, {failed} failed, {len(cases)} total")
    print("=" * 70)

    # Save results to JSON
    output = {
        "test_suite": "STK-01 boundary fixtures",
        "total": len(cases),
        "passed": passed,
        "failed": failed,
        "results": results,
    }

    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixture_results.json")
    with open(output_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nResults saved to: {output_path}")

    # Generate SHA-256 of results
    with open(output_path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    print(f"Results SHA-256: {digest}")

    return failed == 0


if __name__ == "__main__":
    success = run_fixtures()
    sys.exit(0 if success else 1)
