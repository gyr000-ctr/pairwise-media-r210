import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dedupcount import DedupCount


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


def _ref(vals):
    seen = set()
    out = []
    for v in vals:
        seen.add(v)
        out.append(float(len(seen)))
    return out


CASES = [
    ("shape", lambda: isinstance(DedupCount().run([1.0, 2.0, 1.0, 3.0]), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(DedupCount().run([1.0, 2.0, 1.0, 3.0]), _ref([1.0, 2.0, 1.0, 3.0])))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(DedupCount().run([float(i % 25) for i in range(64)]), _ref([float(i % 25) for i in range(64)])))),
    ("prefix", lambda: all(abs(a - b) < 1e-12 for a, b in zip(DedupCount().run([float(i % 25) for i in range(64)])[:4], _ref([float(i % 25) for i in range(64)])[:4]))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(DedupCount().run([1.0]), _ref([1.0])))),
    ("empty_raises", lambda: _raises(lambda: DedupCount().run([]), ValueError)),
    ("type_raises", lambda: _raises(lambda: DedupCount().run('bad'), ValueError)),
    ("cost_small", lambda: (DedupCount().run([1.0, 2.0, 1.0, 3.0]), DedupCount().cost())[1] <= 12),
    ("cost_med", lambda: (DedupCount().run([float(i % 25) for i in range(64)]), DedupCount().cost())[1] <= 80000),
    ("mem_small", lambda: _peak(lambda: DedupCount().run([1.0, 2.0, 1.0, 3.0])) <= 1048576),
    ("mem_med", lambda: _peak(lambda: DedupCount().run([float(i % 25) for i in range(64)])) <= 1048576),
    ("deterministic", lambda: DedupCount().run([1.0, 2.0, 1.0, 3.0]) == DedupCount().run([1.0, 2.0, 1.0, 3.0])),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run([float(i % 997) for i in range(20000)]), _ref([float(i % 997) for i in range(20000)]))))(DedupCount())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run([float(i % 25) for i in range(64)]), _ref([float(i % 25) for i in range(64)]))))(DedupCount())),
    ("tradeoff", lambda: (lambda o: (o.run([float(i % 25) for i in range(64)]), o.cost())[1] <= 80000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run([float(i % 25) for i in range(64)]), _ref([float(i % 25) for i in range(64)]))))(DedupCount())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
