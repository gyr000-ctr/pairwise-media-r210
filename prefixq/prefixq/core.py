"""prefixq

Dynamic range queries that return both the interval sum and the interval
maximum after point updates.

Implementation: an iterative segment tree (power-of-two leaf count) whose
internal nodes hold ``(sum, max)``.  A point update rebuilds one root-to-leaf
path; a range query decomposes the interval into O(log n) canonical nodes and
merges their aggregates.  Every addition and comparison performed while
serving ``run`` is tallied into ``cost()`` so the operation budget can be
checked.
"""

import math


class RangeQuery:
    def __init__(self):
        # Total number of counted additions + comparisons across all runs.
        self._cost = 0

    def run(self, arg):
        if not isinstance(arg, (tuple, list)) or len(arg) != 2:
            raise ValueError("run expects a (values, operations) pair")
        vals, ops = arg
        if not isinstance(vals, (list, tuple)) or len(vals) == 0:
            raise ValueError("values must be a non-empty sequence of numbers")
        if not isinstance(ops, (list, tuple)):
            raise ValueError("operations must be a sequence")

        n = len(vals)

        # Perfect binary tree: leaf count is the smallest power of two >= n.
        size = 1
        while size < n:
            size <<= 1
        base = size
        neg_inf = -math.inf

        # Two compact node arrays: interval sum and interval maximum.
        seg_sum = [0.0] * (size << 1)
        seg_max = [neg_inf] * (size << 1)

        for i, v in enumerate(vals):
            p = base + i
            seg_sum[p] = v
            seg_max[p] = v

        counted = 0

        # Build all internal nodes bottom-up.
        for p in range(size - 1, 0, -1):
            left = p << 1
            right = left | 1

            seg_sum[p] = seg_sum[left] + seg_sum[right]
            counted += 1  # one addition

            a = seg_max[left]
            b = seg_max[right]
            counted += 1  # one comparison
            if a > b:
                seg_max[p] = a
            else:
                seg_max[p] = b

        out = []
        append = out.append

        for op in ops:
            kind = op[0]

            if kind == "q":
                # Inclusive [lo, hi] -> half-open [lo, hi + 1).
                lo = op[1]
                hi = op[2]
                l = base + lo
                r = base + hi + 1

                # Canonical nodes are discovered from both frontiers.  To stay
                # close to a strict left-to-right scan (the reference), fold
                # left-frontier chunks in discovery order and prepend right
                # frontier chunks (they are discovered right-to-left).
                left_sum = 0.0
                right_sum = 0.0
                best = neg_inf

                while l < r:
                    if l & 1:
                        node_sum = seg_sum[l]
                        left_sum += node_sum
                        counted += 1  # addition

                        node_max = seg_max[l]
                        counted += 1  # comparison
                        if node_max > best:
                            best = node_max
                        l += 1

                    if r & 1:
                        r -= 1
                        node_sum = seg_sum[r]
                        right_sum = node_sum + right_sum
                        counted += 1  # addition

                        node_max = seg_max[r]
                        counted += 1  # comparison
                        if node_max > best:
                            best = node_max

                    l >>= 1
                    r >>= 1

                acc = left_sum + right_sum
                counted += 1  # final merge of the two ordered folds

                append(acc)
                append(best)

            else:  # "u": point update at op[1] to op[2]
                idx = op[1]
                value = op[2]

                p = base + idx
                seg_sum[p] = value
                seg_max[p] = value

                p >>= 1
                while p:
                    left = p << 1
                    right = left | 1

                    seg_sum[p] = seg_sum[left] + seg_sum[right]
                    counted += 1  # addition

                    a = seg_max[left]
                    b = seg_max[right]
                    counted += 1  # comparison
                    if a > b:
                        seg_max[p] = a
                    else:
                        seg_max[p] = b

                    p >>= 1

        self._cost += counted
        return out

    def cost(self):
        """Number of additions and comparisons performed so far."""
        return self._cost
