# Builds the game on Windows; "Build for Windows.cmd" starts it. Missing tools are fetched, after a question, into build/tools: no installer, no
# administrator, nothing outside this folder. Plain ASCII, and only what the PowerShell 5.1 of every Windows understands.
#   -Yes   ask nothing (the licences of the tools are then taken as accepted)     -Test  run the tests too
#   -Dlss  also fetch NVIDIA's kit for DLSS and build with it
param([switch]$Yes, [switch]$Test, [switch]$Dlss)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").ProviderPath.Replace('\', '/')
$tools = "$root/build/tools"; $out = "$root/build/windows"; $system = "$env:SystemRoot/System32"
$git = 'https://github.com'
# Exact versions with their checksums. The compiler is never taken from the PC: another version may round differently, and the baked light then no longer fits the world.
$kit = @(
    @{ Id = 'compiler'; What = 'LLVM-MinGW 20261215, C++ compiler'; Has = 'bin/x86_64-w64-mingw32-clang++.exe'; MB = 191; Licence = 'Apache 2.0 with LLVM exception'
       Url = "$git/mstorsjo/llvm-mingw/releases/download/20261215/llvm-mingw-20261215-ucrt-x86_64.zip"; Sha = '3a8a99a53ba23f48e8f9c41214e3170a97aeb1b0b7d9dd2eb4e2c514669a2797' }
    @{ Id = 'dxc'; What = 'Microsoft DirectX shader compiler 1.10.2611'; Has = 'bin/x64/dxcompiler.dll'; MB = 33; Licence = 'LLVM and Microsoft, texts in the zip'
       Url = "$git/microsoft/DirectXShaderCompiler/releases/download/v1.10.2611/dxc_2026_11_26.zip"; Sha = 'c3a3a2ae487b80907671eb2b141749a875fe316f50de228d1bf20eb96374f113' }
    @{ Id = 'cmake'; What = 'CMake 4.5.2'; Has = 'bin/cmake.exe'; MB = 57; Licence = 'BSD'; Command = 'cmake'; Least = '3.24'
       Url = "$git/Kitware/CMake/releases/download/v4.5.2/cmake-4.5.2-windows-x86_64.zip"; Sha = '146cb18047db605762c0ac1297fc52236d6d03ac0b866a40bbd680534d96d01d' }
    @{ Id = 'ninja'; What = 'Ninja 1.13.2, runs the build'; Has = 'ninja.exe'; MB = 1; Licence = 'Apache 2.0'; Command = 'ninja'; Least = '1.10'
       Url = "$git/ninja-build/ninja/releases/download/v1.13.2/ninja-win.zip"; Sha = '07fc8261b42b20e71d1720b39068c2e14ffcee6396b76fb7a795fb460b78dc65' }
    @{ Id = 'python'; What = 'Python 3.14.3, translates the shaders'; Has = 'python.exe'; MB = 12; Licence = 'PSF'; Command = 'python'; Least = '3.8'
       Url = 'https://www.python.org/ftp/python/3.14.3/python-3.14.3-embed-amd64.zip'; Sha = 'ad4961a479dedbeb7c7d113253f8db1b1935586b73c27488712beec4f2c894e6' })
$nvidia = @{ Id = 'streamline'; What = 'NVIDIA Streamline 2.14.16, for DLSS'; Has = 'bin/x64/sl.interposer.dll'; MB = 276; Licence = 'NVIDIA RTX SDKs License'
    Url = "$git/NVIDIA-RTX/Streamline/releases/download/v2.14.16/streamline-sdk-v2.14.16.zip"; Sha = '32041e51db0cab709a271b72a352281b690c2abbd669a827809401a5dd23956b' }

function Say($text, $color = 'Cyan') { Write-Host "`n$text" -ForegroundColor $color }
function Ask($text) { (Read-Host "$text [y/n]") -match '^\s*(y|t)' } # t: "tak"
function Run($what, $exe, $with) { & $exe @with; if ($LASTEXITCODE) { throw "$what failed (code $LASTEXITCODE). The lines above say why." } }

# Where a tool was unpacked, if that was finished: some zips have a folder of their own inside.
function Kept($t) {
    $at = "$tools/$($t.Id)"
    if (Test-Path "$at/ready-$($t.Sha.Substring(0, 8))") {
        foreach ($d in @($at) + @(Get-ChildItem $at -Directory | ForEach-Object { $_.FullName.Replace('\', '/') })) { if (Test-Path "$d/$($t.Has)") { return $d } }
    }
}
# A tool the PC already has, if it runs and is new enough. The "python" that only opens the Store does not run; MSYS2's own tools want other paths.
function Installed($t) {
    if (-not $t.Command) { return }
    $ErrorActionPreference = 'Continue' # 5.1 takes every line on a redirected stderr for an error
    foreach ($c in @(Get-Command $t.Command -CommandType Application -All -ErrorAction SilentlyContinue)) {
        if ($c.Source -match '[\\/]usr[\\/]bin[\\/]') { continue }
        try { $says = (& $c.Source --version 2>$null) -join ' ' } catch { continue }
        if ($LASTEXITCODE -eq 0 -and $says -match '(\d+\.\d+)' -and [version]$Matches[1] -ge [version]$t.Least) { return $c.Source.Replace('\', '/') }
    }
}
function Fetch($t) {
    $at = "$tools/$($t.Id)"; $zip = "$tools/$($t.Id).zip"
    Say "$($t.What), $($t.MB) MB"
    if (Test-Path $at) { Remove-Item $at -Recurse -Force } # an older version, or one that was interrupted
    New-Item $at -ItemType Directory -Force | Out-Null
    Run 'The download' "$system/curl.exe" @('--fail', '--location', '--retry', '3', '--progress-bar', '--output', $zip, $t.Url)
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne $t.Sha) { Remove-Item $zip; throw "The download of $($t.What) is damaged or was changed on the way (wrong checksum). It was deleted; please try again." }
    Run 'Unpacking' "$system/tar.exe" @('-xf', $zip, '-C', $at) # far quicker than Expand-Archive
    Remove-Item $zip
    New-Item "$at/ready-$($t.Sha.Substring(0, 8))" -ItemType File | Out-Null
    if (-not (Kept $t)) { throw "$($t.Has) is missing after unpacking $($t.What). An antivirus program may have removed it." }
}

try {
    Say 'Neon Shuto: build for Windows'
    if (-not [Environment]::Is64BitOperatingSystem -or [Environment]::OSVersion.Version.Build -lt 18362) { throw 'The game needs 64-bit Windows 10, version 1903 or newer.' }
    if ($root.Length -gt 100) { throw "This folder's path is too long for the compiler. Move the project somewhere shorter, such as C:\Games: $root" }
    $exe = @{}; $missing = @()
    foreach ($t in $kit) {
        $d = Kept $t
        $exe[$t.Id] = if ($d) { "$d/$($t.Has)" } else { Installed $t }
        if ($exe[$t.Id]) { Write-Host "  found    $($t.What.Split(',')[0] -replace ' [\d.]+$'): $($exe[$t.Id])" } else { $missing += $t; Write-Host "  missing  $($t.What)" -ForegroundColor Yellow }
    }
    $sdk = Kept $nvidia
    $card = { @(Get-CimInstance Win32_VideoController -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'RTX' }).Count }
    if ($missing) {
        Say 'These can be downloaded now, from their makers and checked, into build\tools (about 1.5 GB unpacked). Nothing is installed in Windows.'
        $missing | ForEach-Object { Write-Host "  $($_.What), $($_.MB) MB, licence: $($_.Licence)`n      $($_.Url)" }
        if (-not $Yes -and -not (Ask "`nDownload $(($missing | ForEach-Object { $_.MB } | Measure-Object -Sum).Sum) MB?")) { throw 'Nothing was downloaded. The game cannot be built without these tools.' }
        if (-not $sdk -and -not $Dlss -and -not $Yes -and (& $card)) {
            Say 'Optional: this PC has an NVIDIA RTX card. DLSS needs NVIDIA''s kit, 276 MB. The game runs without it.'
            Write-Host "  Its licence: $git/NVIDIA-RTX/Streamline/blob/v2.14.16/license.txt"
            $Dlss = Ask 'Do you accept that licence and want DLSS?'
        }
    }
    if ($Dlss -and -not $sdk) { $missing += $nvidia }
    if ($missing) {
        $free = try { [IO.DriveInfo]::new($root.Substring(0, 1)).AvailableFreeSpace } catch { [long]::MaxValue } # a network folder has no letter
        if ($free -lt 4GB) { throw "Only $([math]::Round($free / 1GB, 1)) GB are free on this drive; 4 GB are needed." }
        New-Item $tools -ItemType Directory -Force | Out-Null
        foreach ($t in $missing) { Fetch $t; $exe[$t.Id] = "$(Kept $t)/$($t.Has)" }
        $sdk = Kept $nvidia
    }

    $game = "$out/Neon Shuto.exe"
    if (Get-Process 'Neon Shuto' -ErrorAction SilentlyContinue | Where-Object { $_.Path -and $_.Path.Replace('\', '/') -eq $game }) { throw 'The game is running. Close it and start this again.' }
    Say 'Building. The first time takes a few minutes, later only what changed is built.'
    $bin = Split-Path $exe.compiler; $dxc = (Split-Path $exe.dxc).Replace('\', '/')
    $with = @('-S', $root, '-B', $out, '-G', 'Ninja', "-DCMAKE_MAKE_PROGRAM=$($exe.ninja)", "-DCMAKE_CXX_COMPILER=$($exe.compiler)", "-DCMAKE_RC_COMPILER=$($bin.Replace('\', '/'))/x86_64-w64-mingw32-windres.exe",
        '-DCMAKE_EXE_LINKER_FLAGS=-static', "-DPython3_EXECUTABLE=$($exe.python)", "-DNS_DXC=$dxc", "-DNS_STREAMLINE=$sdk")
    # CMake cannot change these in a build folder that exists, as after moving the project: start that folder afresh then.
    $cache = if (Test-Path "$out/CMakeCache.txt") { Get-Content "$out/CMakeCache.txt" -Encoding UTF8 } else { @() }
    foreach ($line in "CMAKE_HOME_DIRECTORY=$root", 'CMAKE_GENERATOR=Ninja', "CMAKE_CXX_COMPILER=$($exe.compiler)", "NS_DXCOMPILER=$dxc/dxcompiler.dll") {
        if ($cache -and -not (($cache -replace '^(\w+):\w+=', '$1=') -contains $line)) { $with = @('--fresh') + $with; break }
    }
    Run 'Preparing the build' $exe.cmake $with
    Run 'The build' $exe.cmake @('--build', $out)
    if ($Test) { $env:CTEST_OUTPUT_ON_FAILURE = '1'; Run 'A test' $exe.cmake @('--build', $out, '--target', 'test') }
    Say "Done: $($game.Replace('/', '\'))" 'Green'
    Write-Host 'Start it from there; it needs the files next to it. After "git pull", run this again.'
    if (-not $Yes -and (Ask "`nStart the game now?")) { Start-Process $game -WorkingDirectory $out }
    exit 0
} catch {
    Say $_.Exception.Message 'Red'
    exit 1
}
