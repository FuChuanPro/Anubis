param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$PassThruArgs
)
$Root = Split-Path -Parent $PSScriptRoot
$env:PYTHONIOENCODING = "utf-8"
python (Join-Path $Root "core\cli.py") @PassThruArgs
exit $LASTEXITCODE
