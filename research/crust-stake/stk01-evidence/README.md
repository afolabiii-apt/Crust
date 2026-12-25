# STK-01 Evidence: Independent Replay of the Synthetic Crust Stake Model

**Contributor:** afolabiii-apt
**Bounty:** STK-01 (#547)
**Date:** 2026-12-25
**AI Assistance:** Disclosed

## Contents

| File | Description |
|------|-------------|
| `STK-01-REPORT.md` | Full report with results, hashes, and limitations |
| `stake_model.py` | Independent Python oracle for the three instructions |
| `test_boundaries.py` | 68 boundary test cases (units, total, owner, random) |
| `verify_receipt.py` | Receipt replay verification script |
| `test_negative_controls.py` | 6 negative controls (broken rules) |
| `fixture_results.json` | Raw boundary test results |
| `negative_control_results.json` | Raw negative control results |
| `generated_proof.json` | Freshly generated proof receipt |
| `stake_model.so` | Compiled ELF (1,704 bytes) |

## Quick Reproduction

```bash
# From the repo root at compiler revision 70cb54b6:
cd research/crust-stake/stk01-evidence

# 1. Verify receipt replay
python3 verify_receipt.py

# 2. Run boundary fixtures
python3 test_boundaries.py

# 3. Run negative controls (requires Crust compiler)
python3 test_negative_controls.py
```

## Results Summary

- **Hashes:** Source and ELF match reference exactly
- **Rules:** 10/10 proved, 80 paths, 1,316 queries
- **Receipt:** All fields match (except timing)
- **Boundary fixtures:** 68/68 passed
- **Negative controls:** 3/6 caught by prover, 3/6 only by fixtures

## Scope

Synthetic bookkeeping only. No real stake, epochs, rewards, or lamports.
Offline research only. No deployment, signing, or real funds.
