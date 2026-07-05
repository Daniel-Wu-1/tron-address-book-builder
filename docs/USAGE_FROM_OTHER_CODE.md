# 在其他程序中调用这个地址本

## 推荐查询流程

最快、最稳的流程是：

1. 把候选 TRON 地址转成 20 字节 raw20。
2. 如果有 Bloom 文件，先查 Bloom；miss 就直接排除。
3. Bloom hit 或没有 Bloom 时，用 `tron_accounts.raw20.bin` 做精确二分查找。
4. 只有 raw20 精确命中才算地址存在于 Account 状态库。

## Python 精确查询示例

```python
import mmap

ITEM_SIZE = 20


def contains_raw20(raw_path, target):
    with open(raw_path, "rb") as f:
        size = f.seek(0, 2)
        if size % ITEM_SIZE:
            raise ValueError("bad raw20 file size")
        count = size // ITEM_SIZE
        f.seek(0)
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
            lo, hi = 0, count
            while lo < hi:
                mid = (lo + hi) // 2
                item = mm[mid * ITEM_SIZE:(mid + 1) * ITEM_SIZE]
                if item < target:
                    lo = mid + 1
                elif item > target:
                    hi = mid
                else:
                    return True
            return False
```

## C/C++/CUDA 调用建议

`tron_accounts.raw20.bin` 是定长记录文件，可以直接 `mmap` 或读入内存。

CPU 侧精确查询：

```text
record_count = file_size / 20
binary_search(raw20_records, record_count, target_raw20)
```

GPU 侧不建议直接对 20 字节全表做随机二分，因为显存访问不友好。更常见的做法是：

1. CPU 生成 Bloom 或前缀索引。
2. GPU 生成候选地址 raw20 后先做轻量过滤。
3. 对疑似命中结果回传 CPU，用 raw20 文件做最终精确确认。

## 和助记词恢复软件衔接

恢复软件生成地址后，应该保存两类计数：

```text
generated_valid_addresses: 已生成并检查的合法地址数量
bloom_hits: Bloom 可能命中数量
exact_hits: raw20 精确命中数量
```

命中结果建议至少保存：

```text
mnemonic
derivation_path
address_base58
address_raw20_hex
matched_by=bloom+raw20
snapshot_file
snapshot_count
created_at
```
