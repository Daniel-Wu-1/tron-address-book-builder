# Release Checklist

发布 GitHub release 前检查：

```powershell
git status
git ls-files
```

确认没有这些文件：

```text
lib/*.jar
build/
exports/*.raw20.bin
exports/*.txt
exports/*.bloom
TRON 快照压缩包或解压目录
```

建议 release 包含源码即可，不要附带全量地址本。

如果要附带 Windows 源码包：

```powershell
Compress-Archive `
  -Path README.md,LICENSE,CHANGELOG.md,CONTRIBUTING.md,SECURITY.md,requirements.txt,run_export.ps1,src,scripts,docs,exports `
  -DestinationPath tron-address-book-builder-source.zip `
  -Force
```

不要把本地生成的 `tron_accounts.raw20.bin` 打包上传。
