param([switch]$DryRun)

# 壁纸项目统一发布脚本：源码 -> 站点目录 -> 整目录发布（素材必须一起走）
Set-Location -LiteralPath $PSScriptRoot

$src   = Join-Path $PSScriptRoot '壁纸.html'
$site  = Join-Path $PSScriptRoot 'x_site'
$pics  = Join-Path $site 'pics'

if (-not (Test-Path $pics)) { New-Item -ItemType Directory -Force -Path $pics | Out-Null }

Copy-Item -LiteralPath $src -Destination (Join-Path $site '壁纸.html') -Force

$files = Get-ChildItem -LiteralPath $pics -Filter *.jpg
$html  = Get-Content -LiteralPath $src -Raw
$seed  = ([regex]::Match($html, "var X_SEED = \[(.*?)\];", 'Singleline')).Groups[1].Value
$seeded = ([regex]::Matches($seed, 'pics/')).Count

Write-Output ("素材: {0} 张图片 / 页面引用 {1} 条" -f $files.Count, $seeded)
if ($seeded -lt $files.Count) {
    Write-Output "警告: 有图片没被 X_SEED 引用，先跑 x_wallpapers\build_site.py 重建"
}

if ($DryRun) {
    lark-cli apps +deploy --dir ./x_site --entry-file 壁纸.html --app-id app_17k8jnv30ps --dry-run
} else {
    lark-cli apps +deploy --dir ./x_site --entry-file 壁纸.html --app-id app_17k8jnv30ps
}