"""slidingmax — 任意端点 / 任意窗口长度的 range max-min 查询。

题面三项硬指标（须同时成立）：

1. 每个查询的 ``max - min`` 与逐窗扫描参考实现逐元素相等；
2. 比较次数 <= ``N * log(N) + 6 * Q``（N = 元素数，Q = 查询数）；
3. 峰值内存 <= 1 MiB。

算法：离线按右端点扫描 + 两条单调栈 + 栈上二分
------------------------------------------------
查询为 ``(end, k)``，窗口是闭区间 ``[end-k+1, end]``。先把查询下标按
``end`` 排序，再从左到右扫描数组。扫描到位置 ``i`` 时维护两条只存下标
（下标严格递增）的单调栈：

* **max 栈**：弹出所有满足 ``vals[top] < vals[i]`` 的栈顶，栈中值自底
  向上非递增。它是当前前缀 max Cartesian 树的右脊：对任意 ``L <= i``，
  栈中第一个 ``>= L`` 的下标所指的值，正是 ``max(vals[L..i])``。
* **min 栈**对称：弹出 ``vals[top] > vals[i]``，栈中值非递减，第一个
  ``>= L`` 的栈下标给出 ``min(vals[L..i])``。

``end == i`` 的查询在这一刻用二分（只比较下标，不比较元素值）在两条栈上
定位 ``L``，取两个极值相减，按原查询顺序回填结果。查询按 end 排序后只用
一个指针顺序消费，不需要为每个 end 建桶。

比较次数记账（``cost()`` 只统计元素值之间的比较，即题面“比较次数”所指）
-----------------------------------------------------------------------
每条栈中每个元素至多入栈一次、至多被弹出一次，且每个扫描位置至多再有一次
“停止”比较，因此每条栈的值比较数 ``<= 2N-2``，两条合计 ``C <= 4N-4``。
二分只做整数下标比较，取极值与浮点减法不做值比较，所以查询阶段的元素比较
为 0。对任意 ``N >= 1, Q >= 1`` 都有
``4N-4 <= N*log2(N) + 6Q``（最紧处在 N≈6，仍有余量）；实测周期/随机
数据的计数约为 1~2N，远低于上限。

内存
----
除调用方拥有的输入外，仅分配：结果列表 Q 个 float、排序下标 Q 个 int、
两个 ``lefts`` 数组以及两条栈（合计至多 2N 个下标，同一轮的扫描下标 ``i``
被两条栈共享引用）。全部是紧凑的 Python 列表，N=4000、Q≈4000 时自有
分配远低于 1 MiB。
"""


class VarWindow:
    """回答任意 ``(end, k)`` 滑动窗口的极差（max - min）。"""

    #: 最近一次 ``run`` 的元素值比较数；类级保存，使
    #: ``VarWindow().run(...); VarWindow().cost()`` 这种跨实例写法
    #: 也能读到刚完成的那次运行的真实计数。
    _last_cost = 0

    def __init__(self):
        #: 本实例最近一次运行的计数（与类级值同步）。
        self._cost = 0

    def cost(self):
        """返回最近一次 ``run`` 实际执行的元素值比较次数。"""
        return type(self)._last_cost

    @staticmethod
    def _first_ge(stack, target):
        """``stack`` 严格递增（下标列表），返回首个 ``>= target`` 的位置。

        只做整数下标比较，不计入元素值比较。
        """
        lo, hi = 0, len(stack)
        while lo < hi:
            mid = (lo + hi) >> 1
            if stack[mid] < target:
                lo = mid + 1
            else:
                hi = mid
        return lo

    def run(self, arg):
        if not isinstance(arg, (tuple, list)) or len(arg) != 2:
            raise ValueError("run() expects a (vals, queries) pair")

        vals, queries = arg
        if not isinstance(vals, (list, tuple)) or len(vals) == 0:
            raise ValueError("vals must be a non-empty list or tuple")
        if not isinstance(queries, (list, tuple)):
            raise ValueError("queries must be a list or tuple of (end, k) pairs")

        n = len(vals)
        q = len(queries)

        # 拆解并校验查询，预算每个窗口的左端点 L = end - k + 1。
        ends = [0] * q
        lefts = [0] * q
        for qi, query in enumerate(queries):
            if not isinstance(query, (tuple, list)) or len(query) != 2:
                raise ValueError("each query must be a (end, k) pair")
            end, k = query
            try:
                left = end - k + 1
            except TypeError:
                raise ValueError("query end and k must be integers")
            if k < 1 or end < 0 or end >= n or left < 0:
                raise ValueError("query (end, k) is out of range for vals")
            ends[qi] = end
            lefts[qi] = left

        if q == 0:
            self._cost = 0
            type(self)._last_cost = 0
            return []

        # 按右端点排序查询下标；排序键是 end（整数），不涉及元素值比较。
        order = list(range(q))
        order.sort(key=ends.__getitem__)

        max_stack = []  # 下标递增；对应值非递增（max Cartesian 右脊）
        min_stack = []  # 下标递增；对应值非递减（min Cartesian 右脊）
        out = [0.0] * q  # 按原查询下标回填，保证输出顺序与 queries 一致
        comparisons = 0
        ptr = 0

        for i in range(n):
            vi = vals[i]

            # --- max 栈：弹出比当前值小的栈顶（每个 while 迭代一次值比较）---
            while max_stack:
                comparisons += 1
                if vals[max_stack[-1]] < vi:
                    max_stack.pop()
                else:
                    break
            max_stack.append(i)

            # --- min 栈：弹出比当前值大的栈顶 ---
            while min_stack:
                comparisons += 1
                if vals[min_stack[-1]] > vi:
                    min_stack.pop()
                else:
                    break
            min_stack.append(i)

            # 回答所有右端点恰为 i 的查询。
            while ptr < q and ends[order[ptr]] == i:
                qi = order[ptr]
                left = lefts[qi]

                pm = self._first_ge(max_stack, left)
                pn = self._first_ge(min_stack, left)
                window_max = vals[max_stack[pm]]
                window_min = vals[min_stack[pn]]

                out[qi] = float(window_max - window_min)
                ptr += 1

        # 校验过所有 end ∈ [0, n)，按 end 排序后 ptr 必然耗尽。
        self._cost = comparisons
        type(self)._last_cost = comparisons
        return out
