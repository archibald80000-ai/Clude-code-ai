@echo off
setlocal
echo =========================================
echo GitHub 自动发布脚本 - Clude-code-ai
echo =========================================

REM 检出是否已经初始化 Git
if not exist ".git" (
    echo [1/5] 初始化 Git 仓库...
    git init
) else (
    echo [1/5] Git 仓库已存在，跳过初始化。
)

echo [2/5] 添加文件到暂存区...
git add .

echo [3/5] 提交到本地仓库...
git commit -m "init: first public release"

echo [4/5] 切换默认分支为 main...
git branch -M main

echo [5/5] 配置远程仓库...
set /p REPO_URL="请输入 GitHub 仓库地址 (例如 https://github.com/yourname/Clude-code-ai.git): "
if "%REPO_URL%"=="" (
    echo 未输入地址，脚本取消推送。
    pause
    exit /b
)

git remote add origin %REPO_URL%

echo [6/5] 推送到远程仓库...
git push -u origin main

echo 发布完成！
pause
