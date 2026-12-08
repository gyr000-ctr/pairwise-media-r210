# dedupcount

## 题面（可直接粘贴）

每来一个元素就把历史全扫一遍去重，元素变多后耗时按平方增长，内存也跟着涨。目标：各前缀的不同值个数与逐前缀去重一致（逐元素相等）；元素访问次数不超过元素数的 4 倍；峰值内存不超过 1 MB。三项须同时成立。验收：cd dedupcount && python -m pytest tests -q

## 运行方式

```
cd dedupcount && python -m pytest tests -q
```
