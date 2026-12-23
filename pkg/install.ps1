# 笃笃猫御用输入法 · 一键安装（用户级，无需管理员）
$ErrorActionPreference = 'Continue'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  笃笃猫御用 · Wanlon 连笔字体 + Rime 方案" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan

# ---------- 1. 安装字体（用户级） ----------
Add-Type -Namespace Wanlon -Name Nat -MemberDefinition @"
[System.Runtime.InteropServices.DllImport("gdi32.dll", CharSet=System.Runtime.InteropServices.CharSet.Unicode)]
public static extern int AddFontResourceW(string lpFileName);
[System.Runtime.InteropServices.DllImport("user32.dll", CharSet=System.Runtime.InteropServices.CharSet.Unicode)]
public static extern System.IntPtr SendMessageTimeoutW(System.IntPtr hWnd, uint Msg, System.IntPtr wParam, string lParam, uint fuFlags, uint uTimeout, out System.IntPtr lpdwResult);
"@

$fontDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
if (-not (Test-Path $fontDir)) { New-Item -ItemType Directory -Path $fontDir -Force | Out-Null }

$fonts = @(
  @{ File = 'dudu_wanlon.ttf'; Reg = 'Dudu Wanlon (TrueType)' },
  @{ File = 'wanlon_p15.ttf';  Reg = 'Wanlon Regular (TrueType)' }
)

$regPath = 'Software\Microsoft\Windows NT\CurrentVersion\Fonts'
$regKey = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey($regPath)

foreach ($f in $fonts) {
  $src = Join-Path $here $f.File
  if (-not (Test-Path $src)) { Write-Host "  ! 缺少 $($f.File)，跳过" -ForegroundColor Yellow; continue }
  $dst = Join-Path $fontDir $f.File
  Copy-Item -LiteralPath $src -Destination $dst -Force
  $regKey.SetValue($f.Reg, $dst, [Microsoft.Win32.RegistryValueKind]::String)
  $n = [int]([Wanlon.Nat]::AddFontResourceW($dst))
  Write-Host ("  ✓ 字体 {0} → {1}" -f $f.Reg, $dst)
}
$regKey.Close()

# 通知系统字体变化
$HWND_BROADCAST = [IntPtr]0xffff
$WM_FONTCHANGE = 0x001D
$tmp = [IntPtr]::Zero
[void][Wanlon.Nat]::SendMessageTimeoutW($HWND_BROADCAST, $WM_FONTCHANGE, [IntPtr]::Zero, $null, 2, 1000, [ref]$tmp)

# ---------- 2. 部署 Rime 方案 ----------
$rimeDir = Join-Path $env:APPDATA 'Rime'
if (-not (Test-Path $rimeDir)) { New-Item -ItemType Directory -Path $rimeDir -Force | Out-Null }
$luaDir = Join-Path $rimeDir 'lua'
if (-not (Test-Path $luaDir)) { New-Item -ItemType Directory -Path $luaDir -Force | Out-Null }

$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$rimeFiles = @('wanlon.schema.yaml','wanlon.dict.yaml','duducat.custom.yaml')
foreach ($f in $rimeFiles) {
  $src = Join-Path $here $f
  if (-not (Test-Path $src)) { continue }
  $dst = Join-Path $rimeDir $f
  if (Test-Path $dst) { Copy-Item -LiteralPath $dst -Destination ($dst + '.bak_' + $stamp) -Force }
  Copy-Item -LiteralPath $src -Destination $dst -Force
  Write-Host "  ✓ 方案 $f"
}
$luaFiles = @('wanlon_common.lua','wanlon_proc.lua','wanlon_trans.lua')
foreach ($f in $luaFiles) {
  $src = Join-Path $here $f
  if (-not (Test-Path $src)) { continue }
  $dst = Join-Path $luaDir $f
  if (Test-Path $dst) { Copy-Item -LiteralPath $dst -Destination ($dst + '.bak_' + $stamp) -Force }
  Copy-Item -LiteralPath $src -Destination $dst -Force
  Write-Host "  ✓ 脚本 $f"
}

# ---------- 3. 重新部署 ----------
$deployer = $null
foreach ($p in @(
  'C:\Program Files\Rime\weasel-0.17.4\DuDuCatDeployer.exe',
  'C:\Program Files (x86)\Rime\weasel-0.17.4\DuDuCatDeployer.exe'
)) { if (Test-Path $p) { $deployer = $p; break } }

if ($deployer) {
  Write-Host "  → 调用部署器：$deployer /deploy（最多等 120 秒）"
  $dp = Start-Process -FilePath $deployer -ArgumentList '/deploy' -PassThru
  if (-not $dp.WaitForExit(120000)) {
    Write-Host "  · 部署器仍在后台跑，稍等片刻或手动点托盘「重新部署」" -ForegroundColor Yellow
  } else {
    Write-Host "  ✓ 部署完成（退出码 $($dp.ExitCode)）"
  }
} else {
  Write-Host "  ! 未找到 笃笃猫御用(Rime/Weasel) 部署器，请先安装本体后手动「重新部署」" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "安装完毕。使用方法：" -ForegroundColor Green
Write-Host "  1) 在输入法列表里选「万浓猫帝御用」/ 笃笃猫御用"
Write-Host "  2) 打字前把 Word / 记事本的字体设为 Dudu Wanlon（Word 新文档已是默认）"
Write-Host "  3) 候选窗口字体为 Wanlon，自带 plane-15 字形，不会出现方块"
Write-Host ""
Read-Host "按回车关闭"
