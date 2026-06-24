param(
    [Parameter(Mandatory = $true)]
    [string]$RepoUrl,

    [string]$CommitMessage = "Initial commit"
)

$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "找不到 git 命令，请先安装 Git for Windows 并确保已加入 PATH。"
}

$gitUserName = git config --global user.name
$gitUserEmail = git config --global user.email

if ([string]::IsNullOrWhiteSpace($gitUserName) -or [string]::IsNullOrWhiteSpace($gitUserEmail)) {
    throw "请先配置 Git 用户名和邮箱，例如：git config --global user.name \"你的名字\" 和 git config --global user.email \"你的邮箱\"。"
}

Write-Host "初始化 Git 仓库..."
git init

Write-Host "添加文件..."
git add .

Write-Host "创建首次提交..."
git commit -m $CommitMessage

Write-Host "切换到 main 分支..."
git branch -M main

Write-Host "添加远程仓库..."
git remote remove origin 2>$null
git remote add origin $RepoUrl

Write-Host "推送到 GitHub..."
git push -u origin main

Write-Host "发布完成。"