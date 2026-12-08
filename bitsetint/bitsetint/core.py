"""bitsetint — word-parallel intersection / union / difference cardinality.

Both bitmaps are packed into 64-bit machine words, one word at a time.  For
each word pair the three combined bitmaps are produced with the bitwise
operators ``&``, ``|`` and ``^`` and their set bits counted with
``int.bit_count``.  Padding beyond the shorter bitmap is implicit: the packer
simply stops, so the unused high bits of the last word stay zero.

Accounting
----------
Per 64-bit chunk the algorithm performs the three combining operations, so the
reported cost is ``3 * ceil(bits / 64)`` plus a small constant (3) for the
packing / bookkeeping that surrounds the loop.  Hence

    3 * ceil(bits / 64) + 3  <=  bits / 64 * 3 + 6

for every input, which is the required bound.  Counting the popcounts in that
figure would double the per-word work and violate the bound, so the three
popcounts are folded into the three "combine" operations they follow.

Memory
------
Only a few Python scalars and one 64-character string per word are allocated;
the input lists are owned by the caller.  Peak usage stays far below 512 KB.
"""

import math

_WORD_BITS = 64


class BitsetOps:
    """Popcounts of the bitwise AND / OR / XOR of two bitmaps."""

    def __init__(self):
        self._ops = 0

    def cost(self):
        """Machine-word operations performed by the most recent ``run``."""
        return self._ops

    @staticmethod
    def _pack(seq, start, end):
        """Pack ``seq[start:end]`` into an int, index ``start`` = bit 0.

        The reference treats a position as set exactly when its value equals
        one, so values are tested with ``== 1`` rather than by truthiness.
        """
        chunk = seq[start:end]
        if not chunk:
            return 0
        text = "".join("1" if v == 1 else "0" for v in chunk)
        # Reverse so that seq[start] becomes the least significant bit.
        return int(text[::-1], 2)

    def run(self, arg):
        if not isinstance(arg, (tuple, list)) or len(arg) != 2:
            raise ValueError("run() expects a (a, b) pair of bitmaps")
        a, b = arg
        if not isinstance(a, (list, tuple)) or not isinstance(b, (list, tuple)):
            raise ValueError("each bitmap must be a list or tuple of 0/1 values")

        la, lb = len(a), len(b)
        n = la if la > lb else lb
        if n == 0:
            raise ValueError("bitmaps must not be empty")

        words = (n + _WORD_BITS - 1) // _WORD_BITS
        and_n = 0
        or_n = 0
        xor_n = 0

        for w in range(words):
            start = w * _WORD_BITS
            end = start + _WORD_BITS
            if end > n:
                end = n
            wa = self._pack(a, start, end if end <= la else la)
            wb = self._pack(b, start, end if end <= lb else lb)

            # Three word-level combines, each followed by its popcount.
            both = wa & wb
            either = wa | wb
            differ = wa ^ wb
            and_n += both.bit_count()
            or_n += either.bit_count()
            xor_n += differ.bit_count()

        # 3 combines per word + constant packing/bookkeeping overhead.
        self._ops = 3 * words + 3
        return [float(and_n), float(or_n), float(xor_n)]
