"""BTC-R2: Canonical encoding utilities for inert numeric fixtures.

Tests compact_size and little-endian encoding/decoding against known vectors
and boundary fixtures. Deterministic, offline, no network or signing.
"""
from pathlib import Path
import random
import unittest
import hashlib

# Import the Crust interpreter
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from compiler.interp import call, load_module

MAX = 2_100_000_000_000_000
U64_MAX = (1 << 64) - 1
BOUNDARIES = [0, 1, 252, 253, 254, 255,
              256, 65535, 65536, 4294967295, 4294967296,
              MAX - 1, MAX, MAX + 1, U64_MAX]

MODULE = load_module(Path(__file__).with_name("bitcoin_encoding.crust").read_text())


class CompactSizeTests(unittest.TestCase):
    """Test CompactSize (varint) length calculation."""

    def test_known_vectors(self):
        """Known CompactSize lengths from Bitcoin."""
        # 1-byte range: 0 to 252 (0xFC)
        self.assertEqual(call(MODULE, "compact_size_len", 0), 1)
        self.assertEqual(call(MODULE, "compact_size_len", 1), 1)
        self.assertEqual(call(MODULE, "compact_size_len", 252), 1)
        # 3-byte range: 253 (0xFD) to 65535 (0xFFFF)
        self.assertEqual(call(MODULE, "compact_size_len", 253), 3)
        self.assertEqual(call(MODULE, "compact_size_len", 65535), 3)
        # 5-byte range: 65536 (0x10000) to 4294967295 (0xFFFFFFFF)
        self.assertEqual(call(MODULE, "compact_size_len", 65536), 5)
        self.assertEqual(call(MODULE, "compact_size_len", 4294967295), 5)
        # 9-byte range: 4294967296 (0x100000000) to U64_MAX
        self.assertEqual(call(MODULE, "compact_size_len", 4294967296), 9)
        self.assertEqual(call(MODULE, "compact_size_len", U64_MAX), 9)

    def test_boundaries(self):
        """Test all boundary values."""
        for value in BOUNDARIES:
            length = call(MODULE, "compact_size_len", value)
            if value < 253:
                self.assertEqual(length, 1, f"value={value}")
            elif value <= 65535:
                self.assertEqual(length, 3, f"value={value}")
            elif value <= 4294967295:
                self.assertEqual(length, 5, f"value={value}")
            else:
                self.assertEqual(length, 9, f"value={value}")

    def test_canonical_encoding(self):
        """Test that encoded lengths are canonical (no redundancy)."""
        for value in BOUNDARIES:
            length = call(MODULE, "compact_size_len", value)
            is_canonical = call(MODULE, "compact_size_is_canonical", value, length)
            self.assertTrue(is_canonical, f"value={value}, len={length}")

    def test_non_canonical_rejected(self):
        """Test that non-canonical encodings are rejected."""
        # 252 encoded as 3 bytes (should be 1)
        self.assertFalse(call(MODULE, "compact_size_is_canonical", 252, 3))
        # 253 encoded as 1 byte (should be 3)
        self.assertFalse(call(MODULE, "compact_size_is_canonical", 253, 1))
        # 65536 encoded as 3 bytes (should be 5)
        self.assertFalse(call(MODULE, "compact_size_is_canonical", 65536, 3))
        # 4294967296 encoded as 5 bytes (should be 9)
        self.assertFalse(call(MODULE, "compact_size_is_canonical", 4294967296, 5))

    def test_seeded_values(self):
        """Test 1000 seeded random values."""
        rng = random.Random(20261225)
        for _ in range(1000):
            value = rng.choice([
                rng.randrange(U64_MAX + 1),
                rng.randrange(253),
                rng.randrange(65536),
                rng.randrange(4294967296),
            ])
            length = call(MODULE, "compact_size_len", value)
            if value < 253:
                self.assertEqual(length, 1)
            elif value <= 65535:
                self.assertEqual(length, 3)
            elif value <= 4294967295:
                self.assertEqual(length, 5)
            else:
                self.assertEqual(length, 9)


class LittleEndianTests(unittest.TestCase):
    """Test little-endian encoding/decoding."""

    def test_encode_len_known(self):
        """Known LE encoding lengths."""
        self.assertEqual(call(MODULE, "le_encode_len", 0), 1)
        self.assertEqual(call(MODULE, "le_encode_len", 255), 1)
        self.assertEqual(call(MODULE, "le_encode_len", 256), 2)
        self.assertEqual(call(MODULE, "le_encode_len", 65535), 2)
        self.assertEqual(call(MODULE, "le_encode_len", 65536), 4)
        self.assertEqual(call(MODULE, "le_encode_len", 4294967295), 4)
        self.assertEqual(call(MODULE, "le_encode_len", 4294967296), 8)
        self.assertEqual(call(MODULE, "le_encode_len", U64_MAX), 8)

    def test_byte_extraction(self):
        """Test byte_at extraction."""
        # 0x1234567890ABCDEF = 1311768467294899695
        value = 1311768467294899695
        self.assertEqual(call(MODULE, "byte_at", value, 0), 0xEF)  # 239
        self.assertEqual(call(MODULE, "byte_at", value, 1), 0xCD)  # 205
        self.assertEqual(call(MODULE, "byte_at", value, 2), 0xAB)  # 171
        self.assertEqual(call(MODULE, "byte_at", value, 3), 0x90)  # 144
        self.assertEqual(call(MODULE, "byte_at", value, 4), 0x78)  # 120
        self.assertEqual(call(MODULE, "byte_at", value, 5), 0x56)  # 86
        self.assertEqual(call(MODULE, "byte_at", value, 6), 0x34)  # 52
        self.assertEqual(call(MODULE, "byte_at", value, 7), 0x12)  # 18

    def test_le_decode_known(self):
        """Known LE decode vectors."""
        # 0
        self.assertEqual(call(MODULE, "le_decode", 0, 0, 0, 0, 0, 0, 0, 0), 0)
        # 1
        self.assertEqual(call(MODULE, "le_decode", 1, 0, 0, 0, 0, 0, 0, 0), 1)
        # 0xFF00 = 65280
        self.assertEqual(call(MODULE, "le_decode", 0, 255, 0, 0, 0, 0, 0, 0), 65280)
        # 0x1234567890ABCDEF = 1311768467294899695
        self.assertEqual(
            call(MODULE, "le_decode", 239, 205, 171, 144, 120, 86, 52, 18),
            1311768467294899695
        )

    def test_roundtrip_boundaries(self):
        """Test round-trip for all boundary values."""
        for value in BOUNDARIES:
            ok = call(MODULE, "le_roundtrip_ok", value)
            self.assertTrue(ok, f"roundtrip failed for value={value}")

    def test_roundtrip_seeded(self):
        """Test round-trip for 1000 seeded random values."""
        rng = random.Random(20261225)
        for _ in range(1000):
            value = rng.choice([
                rng.randrange(U64_MAX + 1),
                rng.randrange(256),
                rng.randrange(65536),
                rng.randrange(4294967296),
            ])
            ok = call(MODULE, "le_roundtrip_ok", value)
            self.assertTrue(ok, f"roundtrip failed for value={value}")


class AmountEncodingTests(unittest.TestCase):
    """Test amount validation and encoding interplay."""

    def test_valid_amount_boundaries(self):
        """Test amount boundaries."""
        self.assertTrue(call(MODULE, "valid_amount", 0))
        self.assertTrue(call(MODULE, "valid_amount", 1))
        self.assertTrue(call(MODULE, "valid_amount", MAX - 1))
        self.assertTrue(call(MODULE, "valid_amount", MAX))
        self.assertFalse(call(MODULE, "valid_amount", MAX + 1))
        self.assertFalse(call(MODULE, "valid_amount", U64_MAX))

    def test_sum_fits_boundaries(self):
        """Test sum_fits boundaries."""
        self.assertTrue(call(MODULE, "sum_fits", 0, 0))
        self.assertTrue(call(MODULE, "sum_fits", 0, MAX))
        self.assertTrue(call(MODULE, "sum_fits", MAX, 0))
        self.assertTrue(call(MODULE, "sum_fits", 1, MAX - 1))
        self.assertFalse(call(MODULE, "sum_fits", 1, MAX))
        self.assertFalse(call(MODULE, "sum_fits", MAX, 1))
        self.assertFalse(call(MODULE, "sum_fits", MAX + 1, 0))

    def test_subtract_fits_boundaries(self):
        """Test subtract_fits boundaries."""
        self.assertTrue(call(MODULE, "subtract_fits", 0, 0))
        self.assertTrue(call(MODULE, "subtract_fits", 1, 0))
        self.assertTrue(call(MODULE, "subtract_fits", 1, 1))
        self.assertTrue(call(MODULE, "subtract_fits", MAX, MAX))
        self.assertFalse(call(MODULE, "subtract_fits", 0, 1))
        self.assertFalse(call(MODULE, "subtract_fits", MAX, MAX + 1))
        self.assertFalse(call(MODULE, "subtract_fits", MAX + 1, 0))

    def test_amount_encoding_lengths(self):
        """Test that amounts encode with correct CompactSize lengths."""
        # Small amounts: 1 byte (value < 253)
        self.assertEqual(call(MODULE, "compact_size_len", 100), 1)
        # Medium amounts: 3 bytes (253 <= value <= 65535)
        self.assertEqual(call(MODULE, "compact_size_len", 1000), 3)
        # Max amount: 9 bytes (MAX > 4294967295)
        self.assertEqual(call(MODULE, "compact_size_len", MAX), 9)


class ProvenanceTests(unittest.TestCase):
    """Record provenance and hashes for reproducibility."""

    def test_source_hash(self):
        """Record source file hash."""
        source = Path(__file__).with_name("bitcoin_encoding.crust").read_bytes()
        sha = hashlib.sha256(source).hexdigest()
        print(f"\nSource SHA-256: {sha}")
        print(f"Source size: {len(source)} bytes")
        self.assertEqual(len(source), len(source))

    def test_known_vector_provenance(self):
        """Record known vectors and their provenance."""
        vectors = [
            ("CompactSize 0", 0, 1, "compact_size_len"),
            ("CompactSize 252 (0xFC)", 252, 1, "compact_size_len"),
            ("CompactSize 253 (0xFD)", 253, 3, "compact_size_len"),
            ("CompactSize 65535 (0xFFFF)", 65535, 3, "compact_size_len"),
            ("CompactSize 65536 (0x10000)", 65536, 5, "compact_size_len"),
            ("CompactSize 4294967295 (0xFFFFFFFF)", 4294967295, 5, "compact_size_len"),
            ("CompactSize 4294967296 (0x100000000)", 4294967296, 9, "compact_size_len"),
            ("LE 1311768467294899695 (0x1234567890ABCDEF)", 1311768467294899695, 8, "le_encode_len"),
        ]
        print("\nKnown vectors:")
        for name, value, expected_len, fn in vectors:
            actual_len = call(MODULE, fn, value)
            self.assertEqual(actual_len, expected_len, name)
            print(f"  {name}: value={value}, len={actual_len}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
