$WshShell = New-Object -ComObject WScript.Shell
$WorkingDir = "c:\Users\Vipin\OneDrive\Desktop\WebAplications\V-Billings"
$TargetFile = "$WorkingDir\Start_V-Billings.bat"
$IconFile   = "$WorkingDir\assets\logo.ico"

$Desktops = @(
    "$env:USERPROFILE\Desktop",
    "$env:USERPROFILE\OneDrive\Desktop"
)

foreach ($Desktop in $Desktops) {
    if (Test-Path $Desktop) {
        $ShortcutPath = "$Desktop\V-Billings.lnk"
        $Shortcut = $WshShell.CreateShortcut($ShortcutPath)
        $Shortcut.TargetPath = $TargetFile
        $Shortcut.WorkingDirectory = $WorkingDir
        $Shortcut.IconLocation = $IconFile
        $Shortcut.Description = "Launch V-Billings Billing Application"
        $Shortcut.Save()
        Write-Host "✅ Created shortcut at: $ShortcutPath" -ForegroundColor Green
    }
}
