# Contributing

欢迎提交 issue 和 pull request。

## 开发原则

- 不把 TRON 快照、导出的地址本、Bloom 文件、txt 全量地址本提交到仓库。
- 不提交 `lib/*.jar`，RocksDB JNI 由脚本下载。
- 任何改变 raw20 格式、Bloom 格式、地址编码逻辑的 PR，都需要同步更新 `docs/FORMAT.md`。
- 查询结果必须以 `tron_accounts.raw20.bin` 的精确匹配为准，Bloom 只能做预过滤。

## 本地检查

```powershell
python .\scripts\verify_raw20.py --raw .\exports\sample.raw20.bin
python .\scripts\check_raw20.py --raw .\exports\sample.raw20.bin T...
```

Java 编译：

```powershell
.\scripts\prepare_rocksdb.ps1
javac -encoding UTF-8 -cp .\lib\rocksdbjni.jar -d .\build .\src\main\java\ExportTronAccounts.java
```
