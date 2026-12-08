# slidingmax

## 题面（可直接粘贴）

固定窗口下扫两遍还能凑合，但查询的窗口长度不固定后，重扫的代价按窗口长度成倍增长。目标：每个查询的最大减最小与逐窗扫描一致（逐元素相等）；比较次数不超过元素数乘对数再加查询数的 6 倍；峰值内存不超过 1 MB。三项须同时成立。验收：cd slidingmax && python -m pytest tests -q

## 运行方式

```
cd slidingmax && python -m pytest tests -q
```
