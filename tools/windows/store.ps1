# Makes the package for the Microsoft Store from the unpacked zip for players. Needs the Windows SDK; the workflow "Release" runs it. Plain ASCII, for PowerShell 5.1.
#   -Game  the folder with "Neon Shuto.exe"     -Out  the .msix to write
#   -Name, -Publisher, -Shown  the three values of "Product identity" in Partner Center; without them the package is good for tests only
#   -Test  also install it, start the game and remove it again. Needs an administrator, trusts a certificate made for this: only for machines that are thrown away
param([Parameter(Mandatory)][string]$Game, [Parameter(Mandatory)][string]$Out, [string]$Name, [string]$Publisher, [string]$Shown, [switch]$Test)
$ErrorActionPreference = 'Stop'
if (-not $Name) { $Name = 'NeonShuto.Test' }
if (-not $Publisher) { $Publisher = 'CN=Neon Shuto Test' }
if (-not $Shown) { $Shown = 'Neon Shuto Test' }
$Game = (Resolve-Path $Game).ProviderPath; $Out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)
$sdk = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\10.*\x64\makeappx.exe" | Sort-Object { [version]$_.Directory.Parent.Name } | Select-Object -Last 1
if (-not $sdk) { throw 'The Windows SDK is missing (makeappx.exe).' }
function Run($tool, $with) { & (Join-Path $sdk.DirectoryName $tool) @with | Out-Host; if ($LASTEXITCODE) { throw "$tool failed (code $LASTEXITCODE). The lines above say why." } }

# The Store takes no version that starts with 0 and keeps the fourth number for itself: 0.2.0 becomes 1.2.0.0, 1.0.0 becomes 2.0.0.0.
if ((Get-Content "$PSScriptRoot\..\..\CMakeLists.txt" -Raw) -notmatch 'project\(NeonShuto VERSION (\d+)\.(\d+)\.(\d+) ') { throw 'No version in CMakeLists.txt.' }
$version = "$([int]$Matches[1] + 1).$($Matches[2]).$($Matches[3]).0"

$work = Join-Path ([IO.Path]::GetTempPath()) "neon-shuto-store-$PID"; $root = "$work\package"; $art = "$work\art"
New-Item "$art\images", $root -ItemType Directory -Force | Out-Null
Copy-Item "$Game\*" $root -Recurse -Exclude 'READ ME.txt'
foreach ($f in 'Neon Shuto.exe', 'dxcompiler.dll', 'data\art.bin', 'data\models.nsm', 'data\map\map.bin') { if (-not (Test-Path "$root\$f")) { throw "$f is missing in $Game" } }

# Every size Windows asks for, from one picture. "unplated": on the taskbar without a coloured square around it.
Add-Type -AssemblyName System.Drawing
$icon = [Drawing.Image]::FromFile("$PSScriptRoot\store.png")
function Draw($file, $size) {
    $b = New-Object Drawing.Bitmap $size, $size; $g = [Drawing.Graphics]::FromImage($b)
    $g.InterpolationMode = 'HighQualityBicubic'; $g.PixelOffsetMode = 'HighQuality'; $g.DrawImage($icon, 0, 0, $size, $size)
    $b.Save("$art\images\$file.png", [Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $b.Dispose()
}
foreach ($l in @{ File = 'StoreLogo'; Size = 50 }, @{ File = 'Square150x150Logo'; Size = 150 }, @{ File = 'Square44x44Logo'; Size = 44 }) { foreach ($s in 100, 200) { Draw "$($l.File).scale-$s" ($l.Size * $s / 100) } }
foreach ($s in 16, 24, 32, 48, 256) { Draw "Square44x44Logo.targetsize-$s" $s; Draw "Square44x44Logo.targetsize-${s}_altform-unplated" $s }
$icon.Dispose()

$x = { param($t) [Security.SecurityElement]::Escape($t) }
# EntryPoint instead of the newer uap10 attributes: those need Windows 10 version 2004, the game runs from 1903 on.
$manifest = @"
<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10" xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10" xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities" IgnorableNamespaces="uap rescap">
  <Identity Name="$(& $x $Name)" Publisher="$(& $x $Publisher)" Version="$version" ProcessorArchitecture="x64"/>
  <Properties>
    <DisplayName>Neon Shuto</DisplayName>
    <PublisherDisplayName>$(& $x $Shown)</PublisherDisplayName>
    <Logo>images\StoreLogo.png</Logo>
  </Properties>
  <Dependencies><TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.18362.0" MaxVersionTested="10.0.26100.0"/></Dependencies>
  <Resources><Resource Language="en-us"/></Resources>
  <Applications>
    <Application Id="Game" Executable="Neon Shuto.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="Neon Shuto" Description="Open-world racing in Japan" BackgroundColor="transparent" Square150x150Logo="images\Square150x150Logo.png" Square44x44Logo="images\Square44x44Logo.png"/>
    </Application>
  </Applications>
  <Capabilities><rescap:Capability Name="runFullTrust"/></Capabilities>
</Package>
"@
[IO.File]::WriteAllText("$root\AppxManifest.xml", $manifest)

# The index of the pictures' sizes. Only the pictures are shown to makepri, and all sizes stay in one index.
Run 'makepri.exe' @('createconfig', '/cf', "$work\pri.xml", '/dq', 'en-US', '/o')
$c = New-Object Xml.XmlDocument; $c.Load("$work\pri.xml"); foreach ($n in @($c.SelectNodes('//packaging'))) { [void]$n.ParentNode.RemoveChild($n) }; $c.Save("$work\pri.xml")
Run 'makepri.exe' @('new', '/pr', $art, '/cf', "$work\pri.xml", '/mn', "$root\AppxManifest.xml", '/of', "$root\resources.pri", '/o')
Copy-Item "$art\images" $root -Recurse
Run 'makeappx.exe' @('pack', '/d', $root, '/p', $Out, '/o')
Write-Host "Wrote $Out, version $version for $Name, $([math]::Round((Get-Item $Out).Length / 1MB)) MB. It is not signed: the Store does that."

if ($Test) {
    $plain = "$env:LOCALAPPDATA\Neon Shuto"; if (Test-Path $plain) { throw "$plain exists: the test is not for a computer somebody plays on." }
    $try = "$work\test.msix"; Copy-Item $Out $try
    $cert = New-SelfSignedCertificate -Type Custom -Subject $Publisher -KeyUsage DigitalSignature -CertStoreLocation Cert:\CurrentUser\My -TextExtension '2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}'
    Export-Certificate -Cert $cert -FilePath "$work\test.cer" | Out-Null; Import-Certificate "$work\test.cer" -CertStoreLocation Cert:\LocalMachine\TrustedPeople | Out-Null
    Run 'signtool.exe' @('sign', '/fd', 'SHA256', '/sha1', $cert.Thumbprint, $try)
    # Settings of the version from the zip: the packaged game has to find them, and with statistics off it counts nothing on the real server.
    New-Item $plain -ItemType Directory | Out-Null; [IO.File]::WriteAllText("$plain\settings.txt", "file 2`nstatistics 0`n")
    $p = $null
    try {
        Add-AppxPackage $try; $p = Get-AppxPackage $Name; if (-not $p) { throw 'The package is not installed.' }
        $own = "$env:LOCALAPPDATA\Packages\$($p.PackageFamilyName)\LocalCache\Local\Neon Shuto"; $log = $null # new files should land there; accept both and say which
        Start-Process "shell:AppsFolder\$($p.PackageFamilyName)!Game"
        $end = (Get-Date).AddSeconds(180); $says = ''
        while ((Get-Date) -lt $end -and $says -notmatch 'ready after|with Direct3D 11') { Start-Sleep 2; $log = "$own\log.txt", "$plain\log.txt" | Where-Object { Test-Path $_ } | Select-Object -First 1; if ($log) { $f = [IO.File]::Open($log, 'Open', 'Read', 'ReadWrite'); $says = (New-Object IO.StreamReader $f).ReadToEnd(); $f.Dispose() } }
        Write-Host "--- $log`n$says---"
        if ($says -match 'world built' -and $says -match 'graphics chip and driver with Direct3D 11') { Write-Host 'Installed and started from the package; this machine has no graphics for the rest.'; Remove-Item $work -Recurse -Force; return }
        if ($says -notmatch 'ready after') { throw 'The packaged game did not get ready within three minutes.' }
        if ($says -notmatch 'WindowsApps') { throw 'The game did not run from the package.' }
        Start-Sleep 10; $run = Get-Process 'Neon Shuto' -ErrorAction SilentlyContinue; if (-not $run) { throw 'The game stopped by itself.' }
        [void]$run.CloseMainWindow(); if (-not $run.WaitForExit(30000)) { throw 'The game did not close.' }
        $saved = @(Get-ChildItem $plain, $own -Filter 'settings.txt' -ErrorAction SilentlyContinue | Where-Object { $_.Length -gt 200 })
        if (-not $saved) { throw 'The game did not save its settings.' }
        if (-not ($saved | Select-String -Pattern '^statistics 0')) { throw 'The settings of the version from the zip were not taken over.' }
        Write-Host 'Installed, started, saved and closed.'
    } finally {
        Get-Process 'Neon Shuto' -ErrorAction SilentlyContinue | Stop-Process -Force
        if ($p) { Remove-AppxPackage $p.PackageFullName }; Remove-Item $plain -Recurse -Force
        Remove-Item "Cert:\LocalMachine\TrustedPeople\$($cert.Thumbprint)", "Cert:\CurrentUser\My\$($cert.Thumbprint)"
    }
}
Remove-Item $work -Recurse -Force
