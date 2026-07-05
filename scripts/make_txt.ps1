param(
    [string]$Raw = "$PSScriptRoot\..\exports\tron_accounts.raw20.bin",
    [string]$Out = "$PSScriptRoot\..\exports\tron_accounts.txt"
)

$ErrorActionPreference = "Stop"
python "$PSScriptRoot\raw20_to_txt.py" --raw $Raw --out $Out
