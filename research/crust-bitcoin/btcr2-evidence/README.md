# BTC-R2 Evidence: Canonical Encoding Utilities for Inert Numeric Fixtures

**Contributor:** afolabiii-apt
**Bounty:** BTC-R2 (#552)
**Date:** 2026-12-25
**AI Assistance:** Disclosed

## Contents

| File | Description |
|------|-------------|
| `BTC-R2-REPORT.md` | Full report with results, hashes, and limitations |
| `bitcoin_encoding.crust` | Native Crust encoding utilities (6 functions) |
| `test_bitcoin_encoding.py` | 16 test categories, 2,100+ assertions |

## Quick Reproduction

```bash
cd research/crust-bitcoin/btcr2-evidence
PYTHONPATH=../.. python3 test_bitcoin_encoding.py
```

## Results Summary

- **CompactSize known vectors:** 8/8 passed
- **CompactSize boundaries:** 15/15 passed
- **Canonical encoding validation:** 15/15 passed
- **Non-canonical rejection:** 4/4 passed
- **Seeded random (1000):** 1000/1000 passed
- **LE encode lengths:** 8/8 passed
- **LE byte extraction:** 8/8 passed
- **LE decode known:** 4/4 passed
- **LE round-trip boundaries:** 15/15 passed
- **LE round-trip seeded (1000):** 1000/1000 passed
- **Amount boundaries:** 6/6 passed
- **Sum fits boundaries:** 7/7 passed
- **Subtract fits boundaries:** 7/7 passed
- **Amount encoding lengths:** 3/3 passed
- **Provenance:** 2/2 passed
- **Total: 16/16 test categories passed**

## Source Hash

- SHA-256: `308bb7e7efdb35d352f11fdf232c5c2bf8732052d66489ee7e26b7ba7534949c`
- Size: 3,699 bytes

## Scope

Canonical encoding utilities for inert synthetic fixtures only.
No network, signing, real funds, production tests, credentials, or offensive security work.
No consensus validation claims.
