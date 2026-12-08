import math
import os
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prefixq import RangeQuery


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
    vals, ops = arg
    cur = list(vals)
    out = []
    for op in ops:
        if op[0] == "q":
            _, lo, hi = op
            acc = 0.0
            best = cur[lo]
            for i in range(lo, hi + 1):
                acc += cur[i]
                if cur[i] > best:
                    best = cur[i]
            out.append(acc)
            out.append(best)
        else:
            _, i, v = op
            cur[i] = v
    return out


CASES = [
    ("shape", lambda: isinstance(RangeQuery().run(([1.0, 2.0, 3.0], [("q", 0, 2), ("u", 1, 10.0), ("q", 0, 2)])), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(RangeQuery().run(([1.0, 2.0, 3.0], [("q", 0, 2), ("u", 1, 10.0), ("q", 0, 2)])), _ref(([1.0, 2.0, 3.0], [("q", 0, 2), ("u", 1, 10.0), ("q", 0, 2)]))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(RangeQuery().run(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4)), _ref(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4))))),
    ("prefix4", lambda: all(abs(a - b) < 1e-12 for a, b in zip(RangeQuery().run(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4))[:4], _ref(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4))[:4]))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(RangeQuery().run(([1.0], [("q", 0, 0)])), _ref(([1.0], [("q", 0, 0)]))))),
    ("empty_raises", lambda: _raises(lambda: RangeQuery().run(([], [])), ValueError)),
    ("type_raises", lambda: _raises(lambda: RangeQuery().run('bad'), ValueError)),
    ("cost_small", lambda: (RangeQuery().run(([1.0, 2.0, 3.0], [("q", 0, 2), ("u", 1, 10.0), ("q", 0, 2)])), RangeQuery().cost())[1] <= 120),
    ("cost_med", lambda: (RangeQuery().run(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4)), RangeQuery().cost())[1] <= 20000),
    ("mem_small", lambda: _peak(lambda: RangeQuery().run(([1.0, 2.0, 3.0], [("q", 0, 2), ("u", 1, 10.0), ("q", 0, 2)]))) <= 524288),
    ("mem_med", lambda: _peak(lambda: RangeQuery().run(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4))) <= 524288),
    ("deterministic", lambda: RangeQuery().run(([1.0, 2.0, 3.0], [("q", 0, 2), ("u", 1, 10.0), ("q", 0, 2)])) == RangeQuery().run(([1.0, 2.0, 3.0], [("q", 0, 2), ("u", 1, 10.0), ("q", 0, 2)]))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([float(i % 13) for i in range(1024)], [("q", 0, 1023), ("u", 7, 5.0), ("q", 100, 200)] * 30)), _ref(([float(i % 13) for i in range(1024)], [("q", 0, 1023), ("u", 7, 5.0), ("q", 100, 200)] * 30)))))(RangeQuery())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4)), _ref(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4)))))(RangeQuery())),
    ("invariant", lambda: (lambda o: (o.run(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4)), o.cost())[1] <= 20000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4)), _ref(([float(i % 11) for i in range(32)], [("q", 0, 31), ("u", 5, 100.0), ("q", 3, 7)] * 4)))))(RangeQuery())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
