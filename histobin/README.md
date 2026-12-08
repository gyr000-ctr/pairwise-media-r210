# histobin

## 题面（可直接粘贴）

直方图统计对每个样本都重扫一遍区间边界，分箱数变大后耗时按分箱数放大。目标：各箱计数与逐样本判定一致（逐元素相等）；比较与加法次数不超过样本数的 3 倍；峰值内存不超过 512 KB。三项须同时成立。验收：cd histobin && python -m pytest tests -q

## 运行方式

```
cd histobin && python -m pytest tests -q
```
