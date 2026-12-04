param([switch]$NoClean)

# 壁纸流 桌面版打包脚本：把 x_site 整包打进 exe，输出到 app\dist\壁纸流.exe
Set-Location -LiteralPath $PSScriptRoot

$site = Join-Path $PSScriptRoot 'x_site'
$ico  = Join-Path $PSScriptRoot 'app\build_tmp\icon.ico'
$src  = Join-Path $PSScriptRoot 'app\壁纸流.py'

if (-not (Test-Path $site)) { throw "找不到站点目录: $site" }
if (-not (Test-Path $ico))  { throw "找不到图标: $ico（用 app\icon_src.png 转出 ico）" }

$pics = (Get-ChildItem -LiteralPath (Join-Path $site 'pics') -Filter *.jpg).Count
Write-Output ("素材: {0} 张图片" -f $pics)

$args = @(
  '--noconfirm', '--onefile', '--noconsole',
  '--name', '壁纸流',
  '--icon', $ico,
  '--add-data', "$site;site",
  '--distpath', (Join-Path $PSScriptRoot 'app\dist'),
  '--workpath', (Join-Path $PSScriptRoot 'app\build_tmp\work'),
  '--specpath', (Join-Path $PSScriptRoot 'app\build_tmp')
)
if (-not $NoClean) { $args += '--clean' }
$args += $src

& pyinstaller @args | Select-Object -Last 3

$exe = Join-Path $PSScriptRoot 'app\dist\壁纸流.exe'
if (Test-Path $exe) {
  Write-Output ("完成: {0}  {1:N1} MB" -f $exe, ((Get-Item $exe).Length / 1MB))
} else {
  Write-Output "打包失败，exe 未生成"
}