# GitHub'a push script - Render deploy için
# 1. https://github.com/new adresinden boş bir repo oluştur (Public önerilir)
# 2. Repo URL'sini aşağıya yapıştır (örnek: https://github.com/senin-kullanici-adin/serteser-branda-stok.git)
# 3. Bu scripti çalıştır

# Check if git is installed
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Git yüklü değil!" -ForegroundColor Red
    Write-Host "Lütfen Git for Windows'u indirip kur:" -ForegroundColor Yellow
    Write-Host "https://git-scm.com/download/win" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Kurulumdan sonra bu PowerShell penceresini KAPAT ve YENİDEN AÇ," -ForegroundColor Yellow
    Write-Host "sonra tekrar .\push_to_github.ps1 çalıştır." -ForegroundColor Yellow
    exit 1
}

$repoUrl = Read-Host "GitHub repo URL'sini yapıştır (https://github.com/KULLANICI/serteser-branda-stok.git)"

if (-not $repoUrl) {
    Write-Host "Repo URL boş bırakıldı, çıkılıyor." -ForegroundColor Red
    exit
}

cd $PSScriptRoot

Write-Host "Git repo hazırlanıyor..." -ForegroundColor Cyan

# Set git user if not configured (required for commit)
if (-not (git config --global user.name)) {
    $name = Read-Host "Git için adın nedir? (örn: Ali Serdar)"
    git config --global user.name $name
}
if (-not (git config --global user.email)) {
    $email = Read-Host "Git için email adresin nedir? (GitHub email)"
    git config --global user.email $email
}

git init
git add .
git commit -m "Initial Render.com deploy - Serteser Branda Stok (auth, aylık grafik, özet tablo, PDF rapor, SQLite + disk)" 2>$null

git branch -M main
git remote remove origin 2>$null
git remote add origin $repoUrl

Write-Host "Push yapılıyor..." -ForegroundColor Yellow
git push -u origin main

Write-Host ""
Write-Host "✅ Push tamamlandı!" -ForegroundColor Green
Write-Host "Şimdi Render dashboard'a git ve repo'yu seçerek deploy et." -ForegroundColor Green
Write-Host "Detaylar: DEPLOY_RENDER.md ve NEXT_STEPS_RENDER.txt dosyalarında." -ForegroundColor Cyan