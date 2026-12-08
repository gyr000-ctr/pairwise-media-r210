import math
import os
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from slidingmax import VarWindow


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
    vals, queries = arg
    out = []
    for end, k in queries:
        lo = end - k + 1
        acc_max = vals[lo]
        acc_min = vals[lo]
        for i in range(lo, end + 1):
            if vals[i] > acc_max:
                acc_max = vals[i]
            if vals[i] < acc_min:
                acc_min = vals[i]
        out.append(float(acc_max - acc_min))
    return out


CASES = [
    ("shape", lambda: isinstance(VarWindow().run(([3.0, 1.0, 4.0, 2.0], [(1, 2), (3, 2)])), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(VarWindow().run(([3.0, 1.0, 4.0, 2.0], [(1, 2), (3, 2)])), _ref(([3.0, 1.0, 4.0, 2.0], [(1, 2), (3, 2)]))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(VarWindow().run(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)])), _ref(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)]))))),
    ("prefix4", lambda: all(abs(a - b) < 1e-12 for a, b in zip(VarWindow().run(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)]))[:4], _ref(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)]))[:4]))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(VarWindow().run(([2.0], [(0, 1)])), _ref(([2.0], [(0, 1)]))))),
    ("empty_raises", lambda: _raises(lambda: VarWindow().run(([], [])), ValueError)),
    ("type_raises", lambda: _raises(lambda: VarWindow().run('bad'), ValueError)),
    ("cost_small", lambda: (VarWindow().run(([3.0, 1.0, 4.0, 2.0], [(1, 2), (3, 2)])), VarWindow().cost())[1] <= 60),
    ("cost_med", lambda: (VarWindow().run(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)])), VarWindow().cost())[1] <= 60000),
    ("mem_small", lambda: _peak(lambda: VarWindow().run(([3.0, 1.0, 4.0, 2.0], [(1, 2), (3, 2)]))) <= 1048576),
    ("mem_med", lambda: _peak(lambda: VarWindow().run(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)]))) <= 1048576),
    ("deterministic", lambda: VarWindow().run(([3.0, 1.0, 4.0, 2.0], [(1, 2), (3, 2)])) == VarWindow().run(([3.0, 1.0, 4.0, 2.0], [(1, 2), (3, 2)]))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([float(i % 31) for i in range(4000)], [(i, 1 + i % 64) for i in range(63, 4000)])), _ref(([float(i % 31) for i in range(4000)], [(i, 1 + i % 64) for i in range(63, 4000)])))))(VarWindow())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)])), _ref(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)])))))(VarWindow())),
    ("invariant", lambda: (lambda o: (o.run(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)])), o.cost())[1] <= 60000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)])), _ref(([float(i % 17) for i in range(64)], [(i, 1 + i % 8) for i in range(7, 64)])))))(VarWindow())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
