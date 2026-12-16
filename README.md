# strahler-spectrum

Count, rank and unrank sparse ordered binary trees by occupied-leaf count
and Horton–Strahler order. Only Python 3.10+ and the standard library are
required. No random sampling or floating-point counts.

`Spectrum(allowed)` accepts a nonnegative integer whose set bits are the
allowed leaves: bit 0 is the leftmost slot. Empty slots have order 0,
occupied leaves order 1. Each pair of siblings contributes the larger
order, raised by one if the two are equal and nonzero. The width is padded
on the right to a power of two; forbidden slots are never squeezed out.

```pycon
>>> from strahler_spectrum import Spectrum, order
>>> s = Spectrum(0b11101111)
>>> s.counts()[4, 3]  # exactly four occupied leaves, order three
19
>>> c = s.encode(0b10100101)
>>> c
Code(occupied=4, order=3, ordinal=13)
>>> bin(s.decode(*c))
'0b10100101'
>>> order(0b10100101)
3
>>> Spectrum(0).counts()
{(0, 0): 1}

```

Ordinals are zero-based inside each `(occupied, order)` class, not numeric
mask order. Split classes at each node are sorted by left occupancy, then
left order, then right order. Within a split, the right ordinal varies
fastest. Draw a uniform tree of a given class by using
`random.SystemRandom().randrange(s.counts()[h, r])` as the ordinal in `s.decode(h, r, ordinal)`.
An invalid mask or code raises `ValueError`.

Each node's histogram is built by combining pairs of child classes and
multiplying their counts. Repeated shapes of the same width share cached
histograms. Runtime for the histogram is the sum of child class-count
products over unique nontrivial subtrees, excluding big-integer costs.
Memory is proportional to stored class tables and subtree masks. This is
intended for modest occupancy budgets, not millions of allowed leaves.
The standalone `order` routine does not build histograms.

Run `python -B -m unittest -v` and `python -B -m doctest README.md`.
Tests include all allowed shapes on seven slots, all submasks of twelve
slots, holes spanning thousands of slots, and ordinals exceeding 100 bits.

MIT licensed.
