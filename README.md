# TRON 已激活账户地址本构建工具

![Platform](https://img.shields.io/badge/platform-Windows-blue)
![Java](https://img.shields.io/badge/Java-17%2B-orange)
![Python](https://img.shields.io/badge/Python-3.10%2B-green)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

这个项目的用途：从 TRON java-tron 节点数据库快照里的 `database/account` 状态库，导出一个本地精确地址本（这个地址本中包含了目前链上所有的地址）：

```text
tron_accounts.raw20.bin
```

这个文件包含的是某一个快照高度上，TRON Account 状态库里已经存在的账户地址。它适合作为钱包恢复、地址生成、地址筛选程序的本地精确地址库。

如果你只想要人类可读的 `T...` 地址列表，也可以把它转换成：

```text
tron_accounts.txt
```

每行一个 TRON 地址，不包含资产信息。

## 功能特性

- 从 java-tron RocksDB `database/account` 状态库导出精确 raw20 地址本。
- 校验 raw20 文件大小和排序，避免拿坏文件做二分查询。
- 把 raw20 转换成人类可读的 `T...` txt 地址列表。
- 精确查询某个地址是否存在于 raw20 地址本。
- 可选构建 Bloom 过滤器，用于大量候选地址的快速预筛选。
- 提供 Windows PowerShell 脚本，适合在全新 Windows 电脑上一步步操作。

## GitHub 发布版说明

GitHub 仓库只应该包含源码、脚本和文档，不应该上传这些本地生成或大型文件：

```text
lib/*.jar
build/
exports/*.raw20.bin
exports/*.txt
exports/*.bloom
TRON 快照压缩包
TRON 快照解压目录
```

`rocksdbjni.jar` 默认不放进仓库。第一次运行 `run_export.ps1` 时，如果 `lib\rocksdbjni.jar` 不存在，脚本会自动调用 `scripts\prepare_rocksdb.ps1` 下载。

## 快速开始

已经下载并解压好 TRON Lite FullNode RocksDB 快照时，最短流程是：

```powershell
cd C:\tron-address-book-builder

.\run_export.ps1 `
  -AccountDb "C:\tron_snapshot\output-directory\database\account" `
  -OutRaw20 "C:\tron_address_book\tron_accounts.raw20.bin"

python .\scripts\raw20_to_txt.py `
  --raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  --out "C:\tron_address_book\tron_accounts.txt"
```

如果你是第一次接触这个工具，请继续按后面的完整教程操作。

## 先说清楚它包含什么

`tron_accounts.raw20.bin` 包含：

```text
给定 TRON 快照高度上，database/account 里的所有 Account 地址
```

可以理解为这个快照时刻链上所有“已激活 / 已存在于 TRON Account 状态库”的账户地址。

它不包含：

```text
只存在于 TRC20 合约内部余额表里、但没有被激活成 TRON Account 的地址
```

举例：某个地址在 USDT 合约 storage 里有余额记录，但这个地址本身没有 TRX、没有带宽能量状态、没有被创建为 TRON Account，那么它可能不会出现在 `database/account`，也就不会出现在本项目导出的地址本中。

另外，这个地址本不是实时链上状态，而是你下载的那个数据库快照对应时间点的状态。想更新地址本，就重新下载更新的快照并重新导出。

## 官方资料

推荐先看这两个官方页面：

- [TRON Mainnet Database Snapshots](https://developers.tron.network/docs/main-net-database-snapshots)
- [java-tron Node Data Backup and Restore](https://tronprotocol.github.io/documentation-en/using_javatron/backup_restore/)

官方文档里的关键点：

- 数据快照是某个时间点的 TRON 节点数据库备份。
- 可以下载快照来加快节点同步，或直接读取里面的状态数据库。
- 快照通常解压到 `output-directory`。
- LevelDB 和 RocksDB 数据不能混用。
- 本项目读取 RocksDB，所以请下载 RocksDB 快照。

## 项目文件说明

```text
tron-address-book-builder
  README.md                              本说明
  run_export.ps1                         Windows 一键编译并导出 raw20
  requirements.txt                       Python 依赖说明

  src/main/java/ExportTronAccounts.java  Java RocksDB account 导出器

  lib/rocksdbjni.jar                     运行时下载的 RocksDB Java 运行库，GitHub 仓库不包含

  scripts/prepare_rocksdb.ps1            下载 rocksdbjni.jar
  scripts/download_snapshot.ps1          下载并解压 TRON 快照，可选
  scripts/verify_raw20.py                校验 raw20 文件大小和排序
  scripts/raw20_to_txt.py                raw20 转 txt，每行一个 T... 地址
  scripts/check_raw20.py                 查询某地址是否在 raw20 地址本中
  scripts/check_raw20.ps1                Windows 查询封装
  scripts/build_bloom_from_raw20.py      从 raw20 构建 Bloom 过滤器，可选
  scripts/check_bloom.py                 查询 Bloom，可选
  scripts/make_txt.ps1                   Windows txt 转换封装
  scripts/make_bloom.ps1                 Windows Bloom 构建封装
  scripts/tron_address.py                TRON 地址编码/解码工具

  docs/FORMAT.md                         raw20 / txt / Bloom 格式说明
  docs/USAGE_FROM_OTHER_CODE.md          其他程序如何调用地址本

  exports/                               默认输出目录
```

## 全新电脑准备

### 1. 准备系统

建议：

```text
Windows 10/11 64 位
至少 16GB 内存，越大越好
足够磁盘空间，建议预留数百 GB 到 1TB 以上
稳定网络
```

磁盘空间取决于你下载的 TRON 快照大小。`tron_accounts.raw20.bin` 本身相对小很多，因为每个地址只占 20 字节；但快照压缩包和解压后的节点数据库会很大。

### 2. 安装 Java JDK

需要 JDK，不是只有 JRE。建议 Java 17 或更新版本。

安装后打开 PowerShell，检查：

```powershell
java -version
javac -version
```

两个命令都能显示版本才可以。

如果 `java` 可以用但 `javac` 不存在，说明你没有安装 JDK，或者 JDK 的 `bin` 目录没有加入 PATH。

### 3. 安装 Python

建议 Python 3.10 或更新版本。

检查：

```powershell
python --version
```

本项目 Python 脚本不需要第三方库，`requirements.txt` 只是说明用途。

### 4. 解压本项目

把项目解压到一个路径，例如：

```text
C:\tron-address-book-builder
```

下面命令都假设项目在：

```text
C:\tron-address-book-builder
```

如果你放在别的目录，把命令里的路径改成你的实际路径即可。

## 下载 TRON 数据库快照

### 推荐选择

在官方快照页面选择：

```text
Mainnet
Lite FullNode
RocksDB
```

理由：

- 本项目只需要账户状态库 `database/account`，不需要完整历史交易。
- Lite FullNode 快照通常比完整 FullNode 快照更适合这个用途。
- 本项目使用 RocksDB JNI 读取数据库，所以必须选择 RocksDB。

打开：

```text
https://developers.tron.network/docs/main-net-database-snapshots
```

复制最新的 Lite FullNode RocksDB 快照下载地址。

### 方法 A：手动下载

你可以用浏览器或下载工具下载快照压缩包。

下载完成后解压，最终你需要找到类似这样的目录：

```text
C:\tron_snapshot\output-directory\database\account
```

或者：

```text
C:\tron_snapshot\database\account
```

重点：导出时要传入的是 `account` 文件夹，不是 `database` 文件夹，也不是 `output-directory` 文件夹。

### 方法 B：用脚本下载

进入项目目录：

```powershell
cd C:\tron-address-book-builder
```

下载并保留压缩包：

```powershell
.\scripts\download_snapshot.ps1 `
  -SnapshotUrl "把官方快照URL粘贴到这里" `
  -OutDir "C:\tron_snapshot" `
  -Mode File
```

`-Mode File` 的特点：

- 支持断点续传。
- 会先保存压缩包，再解压。
- 需要更多磁盘空间。

如果磁盘空间紧张，可以边下载边解压：

```powershell
.\scripts\download_snapshot.ps1 `
  -SnapshotUrl "把官方快照URL粘贴到这里" `
  -OutDir "C:\tron_snapshot" `
  -Mode Stream
```

`-Mode Stream` 的特点：

- 更省空间。
- 中断后通常需要重新开始。
- 网络不稳定时不如 `-Mode File`。

## 找到 account 数据库目录

快照解压后，打开 PowerShell 搜索：

```powershell
Get-ChildItem -Path "C:\tron_snapshot" -Directory -Recurse -Filter account
```

你要找的是路径里包含 `database\account` 的目录，例如：

```text
C:\tron_snapshot\output-directory\database\account
```

进入这个目录后，里面通常会有 RocksDB 文件，例如：

```text
CURRENT
MANIFEST-...
OPTIONS-...
*.sst
```

如果 `account` 目录为空，或者只有奇怪的普通文本文件，说明你找错目录或解压失败。

## 导出 raw20 精确地址本

进入项目目录：

```powershell
cd C:\tron-address-book-builder
```

运行：

```powershell
.\run_export.ps1 `
  -AccountDb "C:\tron_snapshot\output-directory\database\account" `
  -OutRaw20 "C:\tron_address_book\tron_accounts.raw20.bin"
```

请把 `-AccountDb` 改成你的真实 `database\account` 路径。

成功时会看到类似输出：

```text
account_db=C:\tron_snapshot\output-directory\database\account
out_raw20=C:\tron_address_book\tron_accounts.raw20.bin
column_families:
 - default
rocksdb.estimate-num-keys=...
seen=1000000 exported=1000000 skipped=0 ...
done seen=... exported=... skipped=... out=...
OK: raw20 size is valid and entries are strictly sorted
```

生成结果：

```text
C:\tron_address_book\tron_accounts.raw20.bin
```

这个文件就是精确地址本。

## 测试流程，不导出全量

如果你只是想确认环境没问题，可以先导出 100000 条测试：

```powershell
.\run_export.ps1 `
  -AccountDb "C:\tron_snapshot\output-directory\database\account" `
  -OutRaw20 "C:\tron_address_book\sample.raw20.bin" `
  -Limit 100000
```

注意：带 `-Limit` 的结果不是全量地址本，只能用来测试流程。

全量导出时不要加 `-Limit`。

## 校验 raw20 地址本

导出后建议再校验一次：

```powershell
python .\scripts\verify_raw20.py --raw "C:\tron_address_book\tron_accounts.raw20.bin"
```

看到下面这句才建议正式使用：

```text
OK: raw20 size is valid and entries are strictly sorted
```

查看地址数量：

```powershell
(Get-Item "C:\tron_address_book\tron_accounts.raw20.bin").Length / 20
```

因为 raw20 每条地址固定 20 字节，所以文件大小除以 20 就是地址数量。

## 转换成 txt 人类可读地址本

如果你想得到每行一个 `T...` 地址的文本文件：

```powershell
python .\scripts\raw20_to_txt.py `
  --raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  --out "C:\tron_address_book\tron_accounts.txt"
```

生成：

```text
C:\tron_address_book\tron_accounts.txt
```

格式类似：

```text
T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb
T9yD14Nj9j7xAB4dbGeiX9h8unkKLxmGkn
T...
```

txt 文件比 raw20 大很多，但更适合人工查看、导入文本工具或给其他只支持文本地址的软件使用。

也可以用封装脚本：

```powershell
.\scripts\make_txt.ps1 `
  -Raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  -Out "C:\tron_address_book\tron_accounts.txt"
```

## 查询某个地址是否在地址本里

精确查询 raw20：

```powershell
python .\scripts\check_raw20.py `
  --raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  TJ2YSm7D6HRXbTGz9QwmHBfgmrbxqaw2uk
```

一次查询多个：

```powershell
python .\scripts\check_raw20.py `
  --raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  TNA7vHb6HtWKU6tUrrL4Gq5AKvjPReUfvo `
  TSBTdYkJoBiq3LpoTykKdvm2XpKHqTPFyg `
  TJ2YSm7D6HRXbTGz9QwmHBfgmrbxqaw2uk
```

输出：

```text
地址    hit
地址    miss
```

含义：

```text
hit   存在于这个快照的 Account 状态库
miss  不存在于这个快照的 Account 状态库
```

Windows 封装脚本：

```powershell
.\scripts\check_raw20.ps1 `
  -Raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  -Address "TJ2YSm7D6HRXbTGz9QwmHBfgmrbxqaw2uk"
```

## 构建 Bloom 过滤器，可选

Bloom 文件适合大量候选地址的高速预筛选。

构建：

```powershell
python .\scripts\build_bloom_from_raw20.py `
  --raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  --out "C:\tron_address_book\tron_accounts_1e-6.bloom" `
  --false-positive-rate 0.000001
```

或：

```powershell
.\scripts\make_bloom.ps1 `
  -Raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  -Out "C:\tron_address_book\tron_accounts_1e-6.bloom" `
  -FalsePositiveRate 0.000001
```

查询 Bloom：

```powershell
python .\scripts\check_bloom.py `
  --bloom "C:\tron_address_book\tron_accounts_1e-6.bloom" `
  TJ2YSm7D6HRXbTGz9QwmHBfgmrbxqaw2uk
```

重要：

```text
Bloom miss = 一定不在
Bloom hit  = 可能在
```

Bloom 会有误报，所以最终结果必须再用 `tron_accounts.raw20.bin` 做精确确认。

## 给其他程序调用时怎么用

推荐其他程序直接调用：

```text
tron_accounts.raw20.bin
```

流程：

1. 把 TRON `T...` 地址 Base58Check 解码。
2. 解码结果是 `0x41 + 20字节地址 + 4字节checksum`。
3. 去掉 `0x41` 和 checksum，得到 20 字节 raw20。
4. 在 `tron_accounts.raw20.bin` 里做二分查找。

因为 `tron_accounts.raw20.bin` 是排序后的定长记录文件，查询效率很高。

更详细的格式说明：

```text
docs\FORMAT.md
docs\USAGE_FROM_OTHER_CODE.md
```

## 更新地址本

地址本对应快照时间。如果你想更新到更接近当前链上状态：

1. 下载更新的 TRON Lite FullNode RocksDB 快照。
2. 解压。
3. 重新运行 `run_export.ps1`。
4. 重新生成 txt 或 Bloom。

建议输出文件名带日期：

```text
C:\tron_address_book\tron_accounts_20260705.raw20.bin
C:\tron_address_book\tron_accounts_20260705.txt
C:\tron_address_book\tron_accounts_20260705_1e-6.bloom
```

## 常见错误和解决方法

### 1. PowerShell 不允许运行脚本

错误类似：

```text
running scripts is disabled on this system
```

解决：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

然后重新打开 PowerShell。

如果你不想改策略，也可以临时绕过：

```powershell
powershell -ExecutionPolicy Bypass -File .\run_export.ps1 -AccountDb "..." -OutRaw20 "..."
```

### 2. `javac` 不是内部或外部命令

原因：没有安装 JDK，或者 JDK 没加入 PATH。

检查：

```powershell
java -version
javac -version
```

解决：

- 安装 JDK 17 或更新版本。
- 安装后重新打开 PowerShell。
- 如果仍然不行，把 JDK 的 `bin` 目录加入系统 PATH。

### 3. `python` 不是内部或外部命令

原因：没有安装 Python，或者安装时没有加入 PATH。

解决：

- 安装 Python 3.10 或更新版本。
- 安装时勾选 Add Python to PATH。
- 重新打开 PowerShell。

### 4. 找不到 `database\account`

先搜索：

```powershell
Get-ChildItem -Path "C:\tron_snapshot" -Directory -Recurse -Filter account
```

正确目录一般类似：

```text
...\output-directory\database\account
```

如果没有找到：

- 快照可能还没解压完成。
- 解压目录选错了。
- 下载的可能不是 java-tron 数据库快照。
- 压缩包可能下载损坏。

### 5. `account db directory not found`

原因：`-AccountDb` 路径不存在。

解决：

- 检查路径有没有写错。
- 路径里有空格时必须加英文双引号。
- 传入 `account` 目录，不要传入 `database` 目录。

正确：

```powershell
-AccountDb "C:\tron_snapshot\output-directory\database\account"
```

错误：

```powershell
-AccountDb "C:\tron_snapshot\output-directory\database"
```

### 6. RocksDB 打不开数据库

可能原因：

- 你下载的是 LevelDB 快照，不是 RocksDB。
- 快照没有解压完整。
- 数据库目录被其他程序占用。
- `rocksdbjni.jar` 版本和快照数据库格式不兼容。

解决：

1. 确认官方页面选择的是 RocksDB。
2. 重新解压快照。
3. 不要同时启动 java-tron 节点读取同一个目录。
4. 如果官方 java-tron 版本更新较大，可以更新 `lib\rocksdbjni.jar`。

更新 RocksDB JNI：

```powershell
Remove-Item .\lib\rocksdbjni.jar
.\scripts\prepare_rocksdb.ps1 -Version "9.7.4"
```

如果官方文档说明了新的 RocksDB 版本，把 `9.7.4` 改成对应版本。

### 7. 出现 Java native access 警告

你可能看到：

```text
WARNING: A restricted method in java.lang.System has been called
```

这是新 Java 对 native library 的警告。当前能正常运行时可以忽略。

如果未来 Java 版本直接阻止运行，可以改 Java 参数：

```powershell
java --enable-native-access=ALL-UNNAMED -Xmx4g -cp "lib\rocksdbjni.jar;build" ExportTronAccounts ...
```

### 8. `raw20 file size is not divisible by 20`

原因：raw20 文件不完整或被写坏。

解决：

- 删除这个 raw20 文件。
- 重新导出。
- 确保导出过程中磁盘没有满、程序没有被强制关闭。

### 9. 校验提示 raw20 没有严格排序

原因可能是：

- 输入不是正常的 TRON `database/account` RocksDB。
- 导出过程中混入了其他数据。
- 数据库 key 顺序异常。

解决：

- 确认 `-AccountDb` 路径正确。
- 重新导出。
- 如果仍然失败，不建议把这个 raw20 用于二分精确查询。

### 10. 转 txt 很慢

这是正常的。全量地址很多，txt 转换需要逐条 Base58Check 编码，速度会比 raw20 导出慢。

建议：

- 程序查询使用 raw20。
- 只有确实需要人类可读文件时才转 txt。
- 输出到 SSD，不要输出到慢速 U 盘。

### 11. txt 文件太大

正常。txt 每个地址大约 34 个字符，加换行，比 raw20 的 20 字节大很多。

如果只是给程序查地址，优先用：

```text
tron_accounts.raw20.bin
```

### 12. Bloom 命中了，但 raw20 没命中

这是 Bloom 误报，正常。

最终判断必须以 raw20 精确查询为准。

### 13. 地址有资产但 raw20 里 miss

可能原因：

- 你查的是旧快照，地址是在快照之后才激活的。
- 地址只存在于 TRC20 合约内部余额表，没有被激活成 TRON Account。
- 地址输入错了。
- 你用的不是同一个链或同一个地址格式。

解决：

- 换更新的快照重新导出。
- 在区块浏览器确认该地址是否有 TRON Account 状态。
- 确认地址是 `T...` 主网地址。

### 14. 下载中断

如果用 `-Mode File`，重新运行同一条命令，脚本会调用 `curl -C -` 尝试断点续传。

如果用 `-Mode Stream`，中断后通常需要删除不完整解压目录并重新开始。

### 15. 磁盘满了

解决：

- 删除不完整快照压缩包。
- 删除不完整解压目录。
- 删除不完整输出文件。
- 换更大的磁盘重新下载。

建议把快照和导出的地址本分开放：

```text
C:\tron_snapshot
C:\tron_address_book
```

## 从零开始的完整示例

下面是一套完整流程。假设：

```text
项目目录：C:\tron-address-book-builder
快照目录：C:\tron_snapshot
输出目录：C:\tron_address_book
```

1. 打开 PowerShell。

2. 进入项目目录：

```powershell
cd C:\tron-address-book-builder
```

3. 检查 Java 和 Python：

```powershell
java -version
javac -version
python --version
```

4. 从官方页面下载 Lite FullNode RocksDB 快照并解压到：

```text
C:\tron_snapshot
```

5. 找到 account 目录：

```powershell
Get-ChildItem -Path "C:\tron_snapshot" -Directory -Recurse -Filter account
```

6. 假设找到的是：

```text
C:\tron_snapshot\output-directory\database\account
```

7. 导出 raw20：

```powershell
.\run_export.ps1 `
  -AccountDb "C:\tron_snapshot\output-directory\database\account" `
  -OutRaw20 "C:\tron_address_book\tron_accounts.raw20.bin"
```

8. 再校验一次：

```powershell
python .\scripts\verify_raw20.py --raw "C:\tron_address_book\tron_accounts.raw20.bin"
```

9. 转 txt：

```powershell
python .\scripts\raw20_to_txt.py `
  --raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  --out "C:\tron_address_book\tron_accounts.txt"
```

10. 查询测试：

```powershell
python .\scripts\check_raw20.py `
  --raw "C:\tron_address_book\tron_accounts.raw20.bin" `
  TJ2YSm7D6HRXbTGz9QwmHBfgmrbxqaw2uk
```

到这里，你就得到了两个主要文件：

```text
C:\tron_address_book\tron_accounts.raw20.bin
C:\tron_address_book\tron_accounts.txt
```

其中：

```text
raw20.bin  给程序高速精确查询
txt        给人看或导入普通文本工具
```

## 最终建议

长期使用时建议保留：

```text
tron_accounts.raw20.bin
tron_accounts.txt
tron_accounts_1e-6.bloom
README.md
docs\FORMAT.md
docs\USAGE_FROM_OTHER_CODE.md
```

如果磁盘紧张，最应该保留的是：

```text
tron_accounts.raw20.bin
```

因为 txt 和 Bloom 都可以从 raw20 重新生成。
