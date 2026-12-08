# bitsetint

## 题面（可直接粘贴）

两个十万位位图求交并差，逐位比较要跑三十万次，结果对但慢一个数量级；换成分块后又不一致。目标：交、并、差三个置位数与逐位比较完全一致；机器字操作次数不超过位数除以 64 乘 3 加 6；峰值内存不超过 512 KB。三项须同时成立。验收：cd bitsetint && python -m pytest tests -q

## 运行方式

```
cd bitsetint && python -m pytest tests -q
```
