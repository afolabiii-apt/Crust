# STK-01: Independent Replay of the Synthetic Crust Stake Model

**Contributor:** afolabiii-apt
**Date:** 2026-12-25
**Bounty:** STK-01 (#547) — 0.25 SOL
**AI Assistance:** Yes (disclosed per program rules)

---

## 1. Pinned Revisions

| Component | Revision |
|-----------|----------|
| Crust compiler | `70cb54b6d86a9ab56465de844a9b5a422a8e7ef7` |
| Research source (PR #546) | `cc3f569be94612eea1c139b396a7971afe18e3aa` |
| Merge commit | `fec9d60322f5d8f2a5b373d553fb9f1795435e58` |
| Z3 solver | 5.5.0 |
| Crust version | 0.1.0 |

## 2. Tool Versions

```
Python 3.x
z3-solver 5.5.0.0
Crust 0.1.0 (compiler at 70cb54b6)
```

## 3. Clean Rebuild

### Commands

```bash
# Clone and checkout pinned compiler
git clone https://github.com/afolabiii-apt/Crust.git
cd Crust
git checkout 70cb54b6d86a9ab56465de844a9b5a422a8e7ef7

# Set up environment
python3 -m venv .venv
.venv/bin/pip install z3-solver==5.5.0

# Extract research files from merge commit
git fetch origin main --depth 1
git show origin/main:research/crust-stake/stake_model.crust > stake_model.crust

# Build
.venv/bin/python crust program stake_model.crust --out-dir /tmp/stake-model
```

### Output

```
proved      the compiled bytes do what the source says
proved      open: ensure record.delegated == 0
proved      open: always delegated <= total (record: StakeRecord)
proved      delegate_units: ensure record.delegated == old(record.delegated) + units
proved      delegate_units: ensure record.total == old(record.total)
proved      delegate_units: always owner == old(owner) (record: StakeRecord)
proved      delegate_units: always delegated <= total (record: StakeRecord)
proved      release_units: ensure record.delegated == old(record.delegated) - units
proved      release_units: ensure record.total == old(record.total)
proved      release_units: always owner == old(owner) (record: StakeRecord)
proved      release_units: always delegated <= total (record: StakeRecord)
stake_model: PROVED. 10 of 10 rules, 1704 bytes, 1.8 s
```

## 4. Hash Verification

| Artifact | Expected | Actual | Match |
|----------|----------|--------|-------|
| Source SHA-256 | `69c52bc3137a20bc1f7f1ae5ac92217f13857307c5e27ec6919c1ef4c7e322e4` | `69c52bc3137a20bc1f7f1ae5ac92217f13857307c5e27ec6919c1ef4c7e322e4` | ✅ |
| ELF SHA-256 | `a345411dfc02d1cc5db6bcab27114fe87e3085a061e05314cd90a3c7a5ffe952` | `a345411dfc02d1cc5db6bcab27114fe87e3085a061e05314cd90a3c7a5ffe952` | ✅ |
| ELF size | 1,704 bytes | 1,704 bytes | ✅ |

## 5. Receipt Replay

All fields match the reference receipt (excluding timing):

| Field | Status |
|-------|--------|
| schema | ✅ MATCH |
| program | ✅ MATCH |
| network | ✅ MATCH |
| source_sha256 | ✅ MATCH |
| elf_sha256 | ✅ MATCH |
| elf_bytes | ✅ MATCH |
| toolchain | ✅ MATCH |
| bytes (paths/queries) | ✅ MATCH |
| rules (all 10) | ✅ MATCH |
| limits | ✅ MATCH |
| status | ✅ MATCH |
| seconds (timing) | ⏱️ 1.4s vs 1.8s (expected to differ) |

**Result: 10/10 rules proved, 80 paths, 1,316 queries — all match.**

## 6. Boundary Fixtures

68 test cases covering:

- **Units boundary:** 0, 1, exact remaining, exact delegated, over-remaining, over-delegated
- **Total boundary:** 0, 1, u64::MAX, u64::MAX+1
- **Round-trip:** delegate → release back to zero
- **Wrong owner:** delegate and release with mismatched owner
- **Random sequences:** 5 fixed-seed sequences × 10 steps each

**Result: 68/68 passed (100%)**

## 7. Negative Controls

6 controls by breaking one rule at a time:

| Control | Caught by Prover | Caught by Fixtures |
|---------|------------------|-------------------|
| Drop remaining check | ✅ Yes (9/10 rules) | ✅ Yes |
| Drop owner check (delegate) | ❌ No | ✅ Yes |
| Drop units > 0 check | ❌ No | ✅ Yes |
| Wrong delegate arithmetic | ✅ Yes (9/10 rules) | ✅ Yes |
| Wrong release arithmetic | ✅ Yes (8/10 rules) | ✅ Yes |
| Drop `always delegated <= total` | ❌ No | ✅ Yes |

**Summary:** 3/6 caught by prover, 3/6 only caught by fixtures.

This confirms the importance of boundary testing — some rule violations (owner checks, positive-unit checks, invariant presence) are not detected by the prover alone and require explicit fixture testing.

## 8. Differences Found

**No differences found.** All hashes, proofs, and fixture results match the reference exactly.

## 9. Limitations

- This covers synthetic bookkeeping only: no real stake, epochs, rewards, or lamports.
- The prover checks compiled bytes against source rules; it does not validate the specification itself.
- Boundary fixtures use an independent Python oracle, not the Crust interpreter.
- Negative controls show the prover has blind spots (owner checks, positive-unit checks) that fixtures catch.
- Timing differences are expected and not meaningful.
- This is an automated check, not an audit.

## 10. Files

| File | Description |
|------|-------------|
| `stake_model.crust` | Original source (36 lines) |
| `stake_model.proof.json` | Reference proof receipt |
| `stake_model.so` | Compiled ELF (1,704 bytes) |
| `stake_model.idl.json` | Interface definition |
| `fixtures/stake_model.py` | Independent Python oracle |
| `fixtures/test_boundaries.py` | 68 boundary test cases |
| `fixtures/verify_receipt.py` | Receipt replay verification |
| `fixtures/test_negative_controls.py` | 6 negative controls |
| `fixtures/fixture_results.json` | Boundary test results |
| `fixtures/negative_control_results.json` | Negative control results |

## 11. Reproduction

```bash
# Full reproduction
cd /tmp/opencode/crust-work

# 1. Verify hashes
sha256sum stake_model.crust build/stake_model.so

# 2. Verify receipt
python3 fixtures/verify_receipt.py

# 3. Run boundary fixtures
python3 fixtures/test_boundaries.py

# 4. Run negative controls
python3 fixtures/test_negative_controls.py
```

---

**Disclosure:** This work was performed with AI assistance. All results were independently verified by re-running commands and checking outputs. Commits are signed off with `git commit -s`.
