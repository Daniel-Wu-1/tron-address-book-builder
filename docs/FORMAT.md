# 地址本文件格式

本项目的主产物是 `tron_accounts.raw20.bin`。

## raw20 精确地址本

`tron_accounts.raw20.bin` 是连续拼接的 20 字节地址，不包含 Base58Check 前缀和校验码。

每条记录：

```text
20 bytes: TRON address payload without 0x41 network prefix
```

例如一个普通 TRON 地址 `T...` 的 Base58Check 解码结果是：

```text
0x41 + raw20 + 4-byte checksum
```

本文件只保存中间的 `raw20`。如果文件大小是 `N` 字节，则地址数量是：

```text
N / 20
```

## 排序约定

导出器按 RocksDB key 顺序遍历 `database/account`。在正常 TRON RocksDB account 库上，输出会按 raw20 字节序升序排列。

这个排序非常重要，因为后续可以使用二分查找做精确匹配。生成后请运行：

```powershell
python .\scripts\verify_raw20.py --raw .\exports\tron_accounts.raw20.bin
```

只有看到 `OK: raw20 size is valid and entries are strictly sorted`，才建议把它作为精确地址本使用。

## txt 地址本

`tron_accounts.txt` 是从 raw20 转出来的可读格式，每行一个 `T...` 地址。它体积更大，适合人工检查或喂给只支持文本地址的软件。

生成命令：

```powershell
python .\scripts\raw20_to_txt.py --raw .\exports\tron_accounts.raw20.bin --out .\exports\tron_accounts.txt
```

## Bloom 过滤器

`tron_accounts_1e-6.bloom` 是可选加速文件，适合先快速过滤大量候选地址。

文件头：

```text
TRONBF1
count,bit_count,hash_count,false_positive_rate
<bit array>
```

哈希规则：

```python
digest = hashlib.blake2b(item, digest_size=16).digest()
h1 = int.from_bytes(digest[:8], "little")
h2 = int.from_bytes(digest[8:], "little") or 1
idx = (h1 + i * h2) % bit_count
```

Bloom 可能误报，不能作为最终命中依据。最终必须再用 `tron_accounts.raw20.bin` 做精确二分确认。
