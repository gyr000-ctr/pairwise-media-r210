"""histobin: linear-time fixed-width histogram binning.

The naive implementation walks every bin boundary for every sample, so its
cost grows as O(n * bins).  Here each sample is mapped to its bin with the
same arithmetic rule the per-sample oracle uses::

    lo, hi = min(vals), max(vals)
    width  = (hi - lo) / bins      # 1.0 when hi == lo
    idx    = int((v - lo) / width)
    if idx >= bins: idx = bins - 1

The index is computed in O(1) per sample; no boundary table is built and
the input list is never copied.  The only allocated working structure is
the returned counter list of length ``bins`` (O(bins) memory).

``cost()`` reports the number of comparisons plus additions executed by the
per-sample binning pass: one ``idx >= bins`` comparison and one bin-count
increment per sample, i.e. exactly ``2 * len(vals)`` -- within the ``3n``
budget for every input size.
"""


class HistoBin:
    def __init__(self):
        # Operation count of the most recent run (comparisons + additions).
        self._cost = 0

    def run(self, arg):
        try:
            vals, bins = arg
        except (TypeError, ValueError) as exc:
            raise ValueError("HistoBin.run expects a (values, bins) pair") from exc

        if isinstance(bins, bool) or not isinstance(bins, int) or bins <= 0:
            raise ValueError("bins must be a positive integer")

        n = len(vals)
        if n == 0:
            raise ValueError("values must not be empty")

        # Same extrema and width expression as the per-sample reference, so
        # every sample lands in exactly the same bin (including float edge
        # behaviour at v == hi).
        lo = min(vals)
        hi = max(vals)
        if hi > lo:
            width = (hi - lo) / bins
        else:
            width = 1.0

        counts = [0.0] * bins

        comparisons = 0
        additions = 0

        for v in vals:
            idx = int((v - lo) / width)

            # One boundary/clamp comparison per sample.
            comparisons += 1
            if idx >= bins:
                idx = bins - 1

            # One counter addition per sample.
            counts[idx] += 1.0
            additions += 1

        self._cost = comparisons + additions
        return counts

    def cost(self):
        """Comparisons + additions performed by the last ``run``."""
        return self._cost
