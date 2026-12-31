$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$Launcher = Join-Path $Root "scripts\launch_dashboard.pyw"

$PythonCmd = Get-Command python -ErrorAction Stop
$PythonDir = Split-Path -Parent $PythonCmd.Source
$PythonW = Join-Path $PythonDir "pythonw.exe"
if (-not (Test-Path $PythonW)) {
    $PythonW = $PythonCmd.Source
}

# Copy crisp Egyptian All-Seeing Eye .ico to a clean ASCII folder with fresh versioned name
$IconDir = Join-Path $env:LOCALAPPDATA "AllSeeingEye"
New-Item -ItemType Directory -Force -Path $IconDir | Out-Null
$SourceIco = Join-Path $Root "assets\all_seeing_eye_logo.ico"
$VersionedIco = Join-Path $IconDir "all_seeing_eye_v1.ico"
Copy-Item -Path $SourceIco -Destination $VersionedIco -Force
$IconLocation = "$VersionedIco,0"

$StartMenuDir = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"
# Clean up previous shortcut names so Start Menu stays tidy
foreach ($oldName in @("GC-ARIS 双Harness监控台.lnk", "虚空监视者.lnk", "全视之眼.lnk")) {
    $oldPath = Join-Path $StartMenuDir $oldName
    if (Test-Path $oldPath) { Remove-Item -Path $oldPath -Force }
}

$ShortcutPath = Join-Path $StartMenuDir "全视之眼.lnk"
$Shell = New-Object -ComObject WScript.Shell
$Shortcut = $Shell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $PythonW
$Shortcut.Arguments = "`"$Launcher`""
$Shortcut.WorkingDirectory = $Root
$Shortcut.Description = "全视之眼 · THE ALL-SEEING EYE (Anubis v3.0 双端合作项目监控台)"
$Shortcut.IconLocation = $IconLocation
$Shortcut.Save()

# Flush Windows Shell & Start Menu icon cache immediately
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class VoidShellRefresh {
    [DllImport("shell32.dll", CharSet = CharSet.Auto, SetLastError = true)]
    public static extern void SHChangeNotify(uint wEventId, uint uFlags, IntPtr dwItem1, IntPtr dwItem2);
}
"@
[VoidShellRefresh]::SHChangeNotify(0x08000000, 0x0000, [IntPtr]::Zero, [IntPtr]::Zero)

$ie4 = Join-Path $env:SystemRoot "System32\ie4uinit.exe"
if (Test-Path $ie4) {
    Start-Process -FilePath $ie4 -ArgumentList "-show" -WindowStyle Hidden -Wait -ErrorAction SilentlyContinue
}

# Attempt documented Shell verb for pinning to Taskbar (Windows 11 may restrict programmatic pinning)
$pinned = $false
try {
    $shellApp = New-Object -ComObject Shell.Application
    $folder = $shellApp.Namespace($StartMenuDir)
    $item = $folder.ParseName("全视之眼.lnk")
    if ($item) {
        foreach ($verb in $item.Verbs()) {
            $vname = $verb.Name.Replace("&", "")
            if ($vname -match "固定到任务栏|Pin to taskbar") {
                $verb.DoIt()
                $pinned = $true
                break
            }
        }
    }
} catch {}

Write-Output "START_MENU_CREATED: $ShortcutPath"
Write-Output "ICON_PATH: $VersionedIco"
Write-Output "TASKBAR_PINNED_VIA_VERB: $pinned"
