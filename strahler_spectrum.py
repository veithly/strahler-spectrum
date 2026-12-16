"""Exact counts and enumerative coding of sparse binary trees (Python 3.10+)."""
from collections import defaultdict
from typing import NamedTuple


class Code(NamedTuple):
    """An ordinal in the class of masks with given occupied count and order."""
    occupied: int
    order: int
    ordinal: int


def _nat(x: int) -> None:
    if type(x) is not int or x < 0:
        raise ValueError("expected a nonnegative integer")


def _combine(a: int, b: int) -> int:
    return max(a, b) + int(a == b and a > 0)


def order(mask: int) -> int:
    """Compute order using only occupied leaves. Low bit = leftmost leaf."""
    _nat(mask)
    level = {}
    while mask:
        bit = mask & -mask
        level[bit.bit_length() - 1] = 1
        mask ^= bit
    while len(level) > 1:
        parent = {}
        for j, v in level.items():
            p = j // 2
            parent[p] = _combine(parent.get(p, 0), v)
        level = parent
    return next(iter(level.values()), 0)


class Spectrum:
    """All submasks of an allowed leaf mask. Instances own their DP caches."""
    def __init__(self, allowed: int):
        _nat(allowed)
        # The root width is padded to a power of two; holes stay in place.
        width = 1 << (max(1, allowed.bit_length()) - 1).bit_length()
        self._root = (width, allowed)
        self._cache = {}

    @staticmethod
    def _children(width, mask):
        w = width // 2
        return (w, mask & ((1 << w) - 1)), (w, mask >> w)

    def _classes(self, node):
        if node in self._cache:
            return self._cache[node]
        width, allowed = node
        if not allowed:
            ans = {(0, 0): 1}
        elif width == 1:
            ans = {(0, 0): 1, (1, 1): 1}
        else:
            left, right = self._children(width, allowed)
            counts = defaultdict(int)
            for (i, a), n in self._classes(left).items():
                for (j, b), m in self._classes(right).items():
                    counts[i + j, _combine(a, b)] += n * m
            ans = dict(sorted(counts.items()))
        self._cache[node] = ans
        return ans

    def counts(self) -> dict[tuple[int, int], int]:
        """A copy of the histogram (occupied leaves, order) -> number of masks."""
        return self._classes(self._root).copy()

    def _splits(self, node, occupied, target):
        left, right = self._children(*node)
        for (i, a), n in self._classes(left).items():
            if i > occupied:
                break
            j = occupied - i
            for b in range(target + 1):
                m = self._classes(right).get((j, b), 0)
                if m and _combine(a, b) == target:
                    yield (i, a), (j, b), n * m, m

    def encode(self, mask: int) -> Code:
        """Rank a submask; the ordinal is zero-based within its class."""
        _nat(mask)
        if mask & ~self._root[1]:
            raise ValueError("mask uses forbidden leaves")
        return self._rank(self._root, mask)

    def _rank(self, node, mask):
        if not mask:
            return Code(0, 0, 0)
        width, allowed = node
        if width == 1:
            return Code(1, 1, 0)
        left, right = self._children(width, allowed)
        w = width // 2
        a = self._rank(left, mask & ((1 << w) - 1))
        b = self._rank(right, mask >> w)
        h, s = a.occupied + b.occupied, _combine(a.order, b.order)
        offset = 0
        for x, y, size, stride in self._splits(node, h, s):
            if x == a[:2] and y == b[:2]:
                return Code(h, s, offset + a.ordinal * stride + b.ordinal)
            offset += size
        raise AssertionError("missing class")

    def decode(self, occupied: int, order: int, ordinal: int) -> int:
        """Unrank a code. An empty class has no valid ordinal."""
        for value in (occupied, order, ordinal):
            _nat(value)
        if ordinal >= self._classes(self._root).get((occupied, order), 0):
            raise ValueError("invalid ordinal or empty class")
        return self._unrank(self._root, occupied, order, ordinal)

    def _unrank(self, node, h, s, index):
        if not h:
            return 0
        if node[0] == 1:
            return 1
        left, right = self._children(*node)
        for x, y, size, stride in self._splits(node, h, s):
            if index < size:
                i, j = divmod(index, stride)
                a = self._unrank(left, *x, i)
                b = self._unrank(right, *y, j)
                return a | (b << left[0])
            index -= size
        raise AssertionError("missing ordinal")
