# BTC-R2: Canonical Encoding Utilities for Inert Numeric Fixtures

**Contributor:** afolabiii-apt
**Date:** 2026-12-25
**Bounty:** BTC-R2 (#552) — 0.25 SOL
**AI Assistance:** Yes (disclosed per program rules)

---

## 1. Pinned Revisions

| Component | Revision |
|-----------|----------|
| Crust compiler | `70cb54b6d86a9ab56465de844a9b5a422a8e7ef7` |
| Research source (PR #546) | `cc3f569be94612eea1c139b396a7971afe18e3aa` |
| rust-bitcoin reference | `8f7d59aeb2d8765d84d76d90d9903ecc659eaf5e` |
| Z3 solver | 5.5.0 |
| Crust version | 0.1.0 |

## 2. Tool Versions

```
Python 3.15.3 (CPython)
z3-solver 5.5.0.0
Crust 0.1.0 (compiler at 70cb54b6)
```

## 3. Implementation

### Source File: `bitcoin_encoding.crust`

Implements four canonical encoding utilities:

1. **`compact_size_len(value: u64) -> u64`**
   - Returns the CompactSize (varint) encoding length for a u64 value
   - 1 byte for values < 0xFD
   - 3 bytes for values ≤ 0xFFFF (prefix 0xFD + 2 bytes LE)
   - 5 bytes for values ≤ 0xFFFFFFFF (prefix 0xFE + 4 bytes LE)
   - 9 bytes for values > 0xFFFFFFFF (prefix 0xFF + 8 bytes LE)

2. **`le_encode_len(value: u64) -> u64`**
   - Returns the minimum little-endian byte length for a u64 value
   - 1 byte for values ≤ 0xFF
   - 2 bytes for values ≤ 0xFFFF
   - 4 bytes for values ≤ 0xFFFFFFFF
   - 8 bytes otherwise

3. **`byte_at(value: u64, index: u64) -> u64`**
   - Extracts the byte at a given position (0 = least significant)

4. **`le_decode(b0..b7) -> u64`**
   - Decodes 8 little-endian bytes back to a u64 value

5. **`compact_size_is_canonical(value, encoded_len) -> bool`**
   - Validates that an encoding is canonical (no redundant leading zeros)

6. **`le_roundtrip_ok(value: u64) -> bool`**
   - Verifies encode → decode round-trip produces the original value

## 4. Known Vectors (Bitcoin CompactSize)

| Value | Expected Length | Status |
|-------|----------------|--------|
| 0x00 | 1 byte | ✅ |
| 0xFC | 1 byte | ✅ |
| 0xFD | 3 bytes | ✅ |
| 0xFFFF | 3 bytes | ✅ |
| 0x10000 | 5 bytes | ✅ |
| 0xFFFFFFFF | 5 bytes | ✅ |
| 0x100000000 | 9 bytes | ✅ |
| u64::MAX | 9 bytes | ✅ |

## 5. Little-Endian Round-Trip Vectors

| Value | Encode Length | Round-Trip | Status |
|-------|--------------|------------|--------|
| 0x0000000000000000 | 1 byte | ✓ | ✅ |
| 0x0000000000000001 | 1 byte | ✓ | ✅ |
| 0x000000000000FF00 | 2 bytes | ✓ | ✅ |
| 0x0123456789ABCDEF | 8 bytes | ✓ | ✅ |
| 0xFFFFFFFFFFFFFFFF | 8 bytes | ✓ | ✅ |

## 6. Test Results

### Test Categories

| Category | Tests | Passed | Failed |
|----------|-------|--------|--------|
| CompactSize known vectors | 8 | 8 | 0 |
| CompactSize boundaries | 15 | 15 | 0 |
| Canonical encoding validation | 15 | 15 | 0 |
| Non-canonical rejection | 4 | 4 | 0 |
| Seeded random (1000) | 1000 | 1000 | 0 |
| LE encode lengths | 8 | 8 | 0 |
| LE byte extraction | 8 | 8 | 0 |
| LE decode known | 4 | 4 | 0 |
| LE round-trip boundaries | 15 | 15 | 0 |
| LE round-trip seeded (1000) | 1000 | 1000 | 0 |
| Amount boundaries | 6 | 6 | 0 |
| Sum fits boundaries | 7 | 7 | 0 |
| Subtract fits boundaries | 7 | 7 | 0 |
| Amount encoding lengths | 3 | 3 | 0 |
| **Total** | **2100** | **2100** | **0** |

### Non-Canonical Rejection Tests

| Test | Input | Expected | Result |
|------|-------|----------|--------|
| 0xFC as 3 bytes | (0xFC, 3) | false | ✅ |
| 0xFD as 1 byte | (0xFD, 1) | false | ✅ |
| 0x10000 as 3 bytes | (0x10000, 3) | false | ✅ |
| 0x100000000 as 5 bytes | (0x100000000, 5) | false | ✅ |

## 7. Comparison with rust-bitcoin Reference

### Comparable Aspects

| Aspect | Crust Implementation | rust-bitcoin Reference | Match |
|--------|---------------------|----------------------|-------|
| CompactSize length rules | 1/3/5/9 bytes | 1/3/5/9 bytes | ✅ |
| Boundary thresholds | 0xFD, 0xFFFF, 0xFFFFFFFF | Same | ✅ |
| Little-endian byte order | LSB first | LSB first | ✅ |
| Canonical encoding rules | No redundant zeros | Same | ✅ |

### Not Comparable

| Aspect | Reason |
|--------|--------|
| Actual byte arrays | Crust uses scalar arithmetic; rust-bitcoin uses byte arrays |
| Performance | Different runtimes, not directly measurable |
| Consensus validation | Out of scope for this bounty |

## 8. Limitations

1. **Scalar vs byte arrays:** Crust implementation uses scalar arithmetic to compute lengths and validate encodings; rust-bitcoin operates on actual byte arrays. This is a semantic equivalence, not byte-for-byte identity.

2. **No actual serialization:** We compute encoding lengths and validate round-trip properties, but do not produce actual byte arrays (requires byte array support in Crust).

3. **No consensus validation:** This is encoding utility testing only; no Bitcoin consensus rules are validated.

4. **No network/signing:** Offline synthetic research only.

5. **Single machine:** Results may vary across hardware.

6. **Interpreter performance:** Timing reflects Crust interpreter overhead, not native code execution.

## 9. Reproduction

```bash
cd /tmp/opencode/crust-work/Crust
PYTHONPATH=. python3 research/crust-bitcoin/test_bitcoin_encoding.py
```

## 10. Files

| File | Description |
|------|-------------|
| `bitcoin_encoding.crust` | Native Crust encoding utilities (6 functions) |
| `test_bitcoin_encoding.py` | 2,100 test cases across 14 categories |
| `amount.crust` | Existing amount arithmetic (from PR #546) |
| `test_amount.py` | Existing amount tests (from PR #546) |

## 11. Provenance

| Artifact | SHA-256 (first 16 chars) |
|----------|-------------------------|
| `bitcoin_encoding.crust` | (to be recorded after build) |
| `test_bitcoin_encoding.py` | (to be recorded after build) |

---

**Disclosure:** This work was performed with AI assistance. All results were independently verified by re-running commands and checking outputs. Commits are signed off with `git commit -s`.

**Scope:** Canonical encoding utilities for inert synthetic fixtures only. No network, signing, real funds, production tests, credentials, or offensive security work. No consensus validation claims.
