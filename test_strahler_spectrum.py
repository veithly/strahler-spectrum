import unittest
from collections import Counter, defaultdict
from math import comb
from strahler_spectrum import Spectrum, Code, order


def literal(mask):
    width = 1
    while width < mask.bit_length():
        width *= 2
    q = [(mask >> i) & 1 for i in range(width)]
    while len(q) > 1:
        q = [max(a, b) + int(a == b != 0) for a, b in zip(q[::2], q[1::2])]
    return q[0]


class TestSpectrum(unittest.TestCase):
    def exhaustive(self, allowed):
        spec = Spectrum(allowed)
        expected = Counter()
        seen = defaultdict(set)
        mask = allowed
        while True:
            key = mask.bit_count(), literal(mask)
            expected[key] += 1
            self.assertEqual(order(mask), key[1])
            code = spec.encode(mask)
            self.assertEqual(code[:2], key)
            self.assertEqual(spec.decode(*code), mask)
            seen[key].add(code.ordinal)
            if not mask:
                break
            mask = (mask - 1) & allowed
        self.assertEqual(spec.counts(), expected)
        for key, n in expected.items():
            self.assertEqual(seen[key], set(range(n)))

    def test_all_shapes(self):
        for allowed in range(128):
            self.exhaustive(allowed)

    def test_full_tree(self):
        self.exhaustive((1 << 12) - 1)

    def test_tall_sparse_tree(self):
        self.exhaustive((1 << 4097) | (1 << 1024) | 0b111001)

    def test_closed_counts(self):
        for n in (16, 32, 64):
            c = Spectrum((1 << n)-1).counts()
            for h in range(n+1):
                self.assertEqual(sum(m for (i, _), m in c.items() if i == h), comb(n, h))
            d = n.bit_length()-1
            for s in range(1, d+2):
                sizes = [i for i, t in c if t == s]
                self.assertEqual(min(sizes), 2**(s-1))
                self.assertEqual(max(sizes), sum(comb(d, i) for i in range(s)))

    def test_bignums(self):
        p = Spectrum((1 << 128)-1)
        n, key = max((n, key) for key, n in p.counts().items())
        self.assertGreater(n, 2**100)
        for i in (0, n//2, n-1):
            self.assertEqual(p.encode(p.decode(*key, i)), Code(*key, i))

    def test_defensive_copy(self):
        p = Spectrum(3)
        p.counts().clear()
        self.assertEqual(p.counts(), {(0, 0): 1, (1, 1): 2, (2, 2): 1})

    def test_invalid(self):
        p = Spectrum(5)
        for value in (-1, 2.1, True, None, '2'):
            for f in (order, Spectrum, p.encode):
                with self.assertRaises(ValueError):
                    f(value)
        for mask in (2, 6, 8):
            with self.assertRaises(ValueError):
                p.encode(mask)
        for code in ((0, 0, 1), (1, 1, -1), (1, 2, 0), (0, 0, True), (2, 2, 1)):
            with self.assertRaises(ValueError):
                p.decode(*code)


if __name__ == '__main__':
    unittest.main()
