param([string]$HostAlias='memory-server',[string]$Pythonw=(Get-Command pythonw.exe).Source)
$ErrorActionPreference='Stop'
$dir=Join-Path $env:LOCALAPPDATA AI-Memory-Hub
$desktop=[Environment]::GetFolderPath('DesktopDirectory')
$path=Join-Path $desktop 'AI Memory.lnk'
if((Test-Path $path) -and !(Test-Path "$dir\sync.py")){throw 'Shortcut already exists'}
if(!(Test-Path $Pythonw)){throw 'pythonw not found'}
New-Item -ItemType Directory -Force -Path "$dir\Inbox" | Out-Null
$running=Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | Where-Object { $_.CommandLine -like "*$dir\sync.py*" }
Copy-Item "$PSScriptRoot\bridge.py" $dir
Copy-Item "$PSScriptRoot\quick.py" $dir
if(Test-Path "$dir\sync.py"){Copy-Item "$dir\sync.py" "$dir\sync.py.bak"}
Copy-Item "$PSScriptRoot\sync.py" $dir
$cfg=if(Test-Path "$dir\local.json"){Get-Content "$dir\local.json" -Raw -Encoding utf8 | ConvertFrom-Json}else{[pscustomobject]@{MEMORY_HOST=$HostAlias}}
$cfg | ConvertTo-Json | Set-Content "$dir\local.json" -Encoding utf8
$ws=New-Object -ComObject WScript.Shell
$link=$ws.CreateShortcut($path)
$link.TargetPath=$Pythonw
$link.Arguments='"'+$dir+'\quick.py"'
$link.WorkingDirectory=$dir
$link.Hotkey='CTRL+ALT+M'
$link.Save()
$start=$ws.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Startup')) 'AI-Memory-Hub.lnk'))
$start.TargetPath=$Pythonw
$start.Arguments='"'+$dir+'\sync.py"'
$start.WorkingDirectory=$dir
$start.Save()
if($running){
    foreach($proc in $running){
        $live=Get-CimInstance Win32_Process -Filter "ProcessId=$($proc.ProcessId)"
        if($live.Name -eq 'pythonw.exe' -and $live.CommandLine -like "*$dir\sync.py*"){Stop-Process -Id $proc.ProcessId}
    }
}
Start-Process -WindowStyle Hidden -FilePath $Pythonw -ArgumentList $start.Arguments -WorkingDirectory $dir
$ws.CreateShortcut($path).Hotkey
