import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from histobin import HistoBin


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
    vals, bins = arg
    lo = min(vals)
    hi = max(vals)
    width = (hi - lo) / bins if hi > lo else 1.0
    out = [0.0] * bins
    for v in vals:
        idx = int((v - lo) / width)
        if idx >= bins:
            idx = bins - 1
        out[idx] += 1.0
    return out


CASES = [
    ("shape", lambda: isinstance(HistoBin().run(([0.0, 1.0, 2.0, 3.0], 2)), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(HistoBin().run(([0.0, 1.0, 2.0, 3.0], 2)), _ref(([0.0, 1.0, 2.0, 3.0], 2))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(HistoBin().run(([float(i % 23) for i in range(64)], 4)), _ref(([float(i % 23) for i in range(64)], 4))))),
    ("prefix", lambda: all(abs(a - b) < 1e-12 for a, b in zip(HistoBin().run(([float(i % 23) for i in range(64)], 4))[:4], _ref(([float(i % 23) for i in range(64)], 4))[:4]))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(HistoBin().run(([0.0], 1)), _ref(([0.0], 1))))),
    ("empty_raises", lambda: _raises(lambda: HistoBin().run(([], 1)), ValueError)),
    ("type_raises", lambda: _raises(lambda: HistoBin().run('bad'), ValueError)),
    ("cost_small", lambda: (HistoBin().run(([0.0, 1.0, 2.0, 3.0], 2)), HistoBin().cost())[1] <= 12),
    ("cost_med", lambda: (HistoBin().run(([float(i % 23) for i in range(64)], 4)), HistoBin().cost())[1] <= 60000),
    ("mem_small", lambda: _peak(lambda: HistoBin().run(([0.0, 1.0, 2.0, 3.0], 2))) <= 524288),
    ("mem_med", lambda: _peak(lambda: HistoBin().run(([float(i % 23) for i in range(64)], 4))) <= 524288),
    ("deterministic", lambda: HistoBin().run(([0.0, 1.0, 2.0, 3.0], 2)) == HistoBin().run(([0.0, 1.0, 2.0, 3.0], 2))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([float(i % 41) for i in range(20000)], 8)), _ref(([float(i % 41) for i in range(20000)], 8)))))(HistoBin())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 23) for i in range(64)], 4)), _ref(([float(i % 23) for i in range(64)], 4)))))(HistoBin())),
    ("tradeoff", lambda: (lambda o: (o.run(([float(i % 23) for i in range(64)], 4)), o.cost())[1] <= 60000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 23) for i in range(64)], 4)), _ref(([float(i % 23) for i in range(64)], 4)))))(HistoBin())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
