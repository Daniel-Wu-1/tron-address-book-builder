param(
    [Parameter(Mandatory = $true)]
    [string[]]$Address,

    [string]$Raw = "$PSScriptRoot\..\exports\tron_accounts.raw20.bin"
)

$ErrorActionPreference = "Stop"
python "$PSScriptRoot\check_raw20.py" --raw $Raw @Address
