$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
python -m unittest discover -s . -p 'testes_*.py' -v
