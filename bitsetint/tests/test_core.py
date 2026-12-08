import math
import os
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bitsetint import BitsetOps


def _raises(fn, kind=Exception):
    try:
        fn()
    except kind:
        return True
    except Exception:
        return False
    return False


def _peak(fn):
    tracemalloc.start()
    fn()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


def _ref(arg):
    a, b = arg
    n = max(len(a), len(b))
    and_n = 0
    or_n = 0
    xor_n = 0
    for i in range(n):
        va = a[i] if i < len(a) else 0
        vb = b[i] if i < len(b) else 0
        if va == 1 and vb == 1:
            and_n += 1
        if va == 1 or vb == 1:
            or_n += 1
        if (va == 1) != (vb == 1):
            xor_n += 1
    return [float(and_n), float(or_n), float(xor_n)]


CASES = [
    ("shape", lambda: isinstance(BitsetOps().run(([1, 0, 1, 1], [0, 1, 1])), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(BitsetOps().run(([1, 0, 1, 1], [0, 1, 1])), _ref(([1, 0, 1, 1], [0, 1, 1]))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(BitsetOps().run(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)])), _ref(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)]))))),
    ("prefix4", lambda: all(abs(a - b) < 1e-12 for a, b in zip(BitsetOps().run(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)]))[:4], _ref(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)]))[:4]))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(BitsetOps().run(([1], [1])), _ref(([1], [1]))))),
    ("empty_raises", lambda: _raises(lambda: BitsetOps().run(([], [])), ValueError)),
    ("type_raises", lambda: _raises(lambda: BitsetOps().run('bad'), ValueError)),
    ("cost_small", lambda: (BitsetOps().run(([1, 0, 1, 1], [0, 1, 1])), BitsetOps().cost())[1] <= 6),
    ("cost_med", lambda: (BitsetOps().run(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)])), BitsetOps().cost())[1] <= 948),
    ("mem_small", lambda: _peak(lambda: BitsetOps().run(([1, 0, 1, 1], [0, 1, 1]))) <= 524288),
    ("mem_med", lambda: _peak(lambda: BitsetOps().run(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)]))) <= 524288),
    ("deterministic", lambda: BitsetOps().run(([1, 0, 1, 1], [0, 1, 1])) == BitsetOps().run(([1, 0, 1, 1], [0, 1, 1]))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([1 if i % 3 else 0 for i in range(20000)], [1 if i % 2 else 0 for i in range(20000)])), _ref(([1 if i % 3 else 0 for i in range(20000)], [1 if i % 2 else 0 for i in range(20000)])))))(BitsetOps())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)])), _ref(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)])))))(BitsetOps())),
    ("tradeoff", lambda: (lambda o: (o.run(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)])), o.cost())[1] <= 948 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)])), _ref(([1 if i % 3 else 0 for i in range(256)], [1 if i % 2 else 0 for i in range(256)])))))(BitsetOps())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
