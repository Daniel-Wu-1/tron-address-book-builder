# Security Policy

## Sensitive Data

This project never needs private keys, mnemonic phrases, wallet passwords, or passphrases.

Do not paste or upload:

- mnemonic phrases
- private keys
- wallet files
- exchange API keys
- private recovery notes

The intended input is a public TRON node database snapshot, specifically the RocksDB `database/account` directory.

## Reporting

If you find a bug that can corrupt output files, produce false exact matches, or cause unsafe handling of local files, please open a GitHub issue with:

- operating system
- Java version
- Python version
- command used
- exact error output

Do not include secrets or wallet recovery material in issues.
