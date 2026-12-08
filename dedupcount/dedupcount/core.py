"""dedupcount

逐前缀统计不同值个数。

朴素做法每来一个元素就扫描全部历史，元素访问次数为 O(n^2)。
这里用哈希集合保存已出现的值：每个元素只从输入中访问一次，
membership 判断平均 O(1)，总访问次数为 n（<= 4n）；
除必须返回的结果列表外，额外内存只与不同值个数成正比。
"""


class DedupCount:
    def __init__(self):
        self._cost = 0
        self._seen = set()

    def run(self, arg):
        if not isinstance(arg, list) or len(arg) == 0:
            raise ValueError("arg must be a non-empty list")

        self._cost = 0
        seen = set()
        out = []
        distinct = 0

        for v in arg:
            # 每个元素只访问一次；哈希判断代替全量历史扫描
            self._cost += 1
            if v not in seen:
                seen.add(v)
                distinct += 1
            out.append(float(distinct))

        self._seen = seen
        return out

    def cost(self):
        return self._cost
