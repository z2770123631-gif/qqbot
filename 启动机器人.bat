@echo off
echo ========================================
echo    QQ AI聊天机器人 启动脚本
echo ========================================
echo.
echo [1/2] 启动NapCat...
start "" /D "D:\mimo\qq-bot\NapCat\NapCat.44498.Shell" napcat.bat
echo [2/2] 等待NapCat启动（15秒）...
timeout /t 15 /nobreak >nul
echo [3/2] 启动机器人...
cd /d D:\mimo\qq-bot
python main.py
pause
