param(
    [string]$Raw = "$PSScriptRoot\..\exports\tron_accounts.raw20.bin",
    [string]$Out = "$PSScriptRoot\..\exports\tron_accounts_1e-6.bloom",
    [double]$FalsePositiveRate = 0.000001
)

$ErrorActionPreference = "Stop"
python "$PSScriptRoot\build_bloom_from_raw20.py" --raw $Raw --out $Out --false-positive-rate $FalsePositiveRate
