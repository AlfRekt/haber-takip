# Starts the local Paperclip server for this project.
# Refreshes PATH from the registry first, so agents can find tools installed
# after this terminal was opened (claude, graphify).
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
Set-Location (Join-Path $PSScriptRoot '..\..')
paperclipai run --config '.paperclip\instances\default\config.json'
