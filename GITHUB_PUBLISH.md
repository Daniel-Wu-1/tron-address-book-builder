# GitHub 发布步骤

## 1. 在 GitHub 创建仓库

建议仓库名：

```text
tron-address-book-builder
```

仓库描述可以写：

```text
Export exact TRON Account-state address books from java-tron RocksDB snapshots.
```

是否公开由你决定。公开仓库不要上传任何钱包助记词、私钥、快照、导出的地址本或本地日志。

## 2. 本地提交

```powershell
cd C:\Users\Administrator\Desktop\JT\tron-address-book-builder

git status
git add .
git commit -m "Initial release"
```

提交前确认没有这些文件：

```text
lib\rocksdbjni.jar
build\
exports\*.raw20.bin
exports\*.txt
exports\*.bloom
```

## 3. 推送到 GitHub

把下面的 URL 换成你的 GitHub 仓库地址：

```powershell
git branch -M main
git remote add origin https://github.com/YOUR_NAME/tron-address-book-builder.git
git push -u origin main
```

## 4. 发布 Release

GitHub 页面：

```text
Releases -> Draft a new release
```

建议 tag：

```text
v0.1.0
```

Release 内容可以参考 `CHANGELOG.md`。

不要把本地生成的全量地址本上传到 release。源码包让 GitHub 自动生成即可。
