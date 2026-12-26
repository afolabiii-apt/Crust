# BTC-R3 Evidence: Inert Bitcoin Data Representation and Round-Trip Evidence

This directory contains evidence for BTC-R3 bounty: bounded native Crust representation for Bitcoin block-header fields with structural round-trip fixtures compared with pinned rust-bitcoin.

## Files

- `bitcoin_header.crust` - Native Crust source for block-header representation
- `test_bitcoin_header.py` - Python test harness for round-trip verification
- `BTC-R3-REPORT.md` - Full report with results and analysis

## Test Results

| Category | Tests | Passed |
|----------|-------|--------|
| Known Headers | 5 | 5 |
| Boundary Values | 18 | 18 |
| Seeded Random | 1000 | 1000 |
| Endian Detection | 1 | 1 |
| Header Hash Comparison | 5 | 5 |
| Field Extraction | 1 | 1 |
| **Total** | **1030** | **1030** |

**Status:** ✅ All tests passed

## Reproducible Commands

```bash
# Run all tests
python3 test_bitcoin_header.py

# View source
cat bitcoin_header.crust

# Verify source hash
sha256sum bitcoin_header.crust
```

## Pinned Revisions

- Crust compiler: `70cb54b6d86a9ab56465de844a9b5a422a8e7ef7`
- Research source (PR #546): `cc3f569be94612eea1c139b396a7971afe18e3aa`
- rust-bitcoin reference: `8f7d59aeb2d8765d84d76d90d9903ecc659eaf5e`
- Z3 solver: 5.5.0

## Scope

- ✅ Synthetic inert data only
- ✅ Structural representation only
- ✅ Round-trip evidence only
- ❌ No validation or consensus assurance
- ❌ No witness/segwit support
- ❌ No real blockchain data

## AI Assistance

Disclosed per program rules. All results independently reviewed and verified.
