@echo off
chcp 65001 >nul
echo ========================================
echo 快速打包为可执行文件
echo ========================================
echo.

echo 步骤1: 检查 PyInstaller...
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller 未安装，正在安装...
    pip install pyinstaller
    if errorlevel 1 (
        echo 安装失败，请手动运行: pip install pyinstaller
        pause
        exit /b 1
    )
) else (
    echo PyInstaller 已安装
)

echo.
echo 步骤2: 开始打包 GUI 版本...
echo.

pyinstaller --name=地理编码距离计算工具 ^
    --onefile ^
    --windowed ^
    --add-data="config.ini.example;." ^
    --hidden-import=PyQt5.QtCore ^
    --hidden-import=PyQt5.QtGui ^
    --hidden-import=PyQt5.QtWidgets ^
    --hidden-import=requests ^
    --hidden-import=configparser ^
    geocode_gui.py

if errorlevel 1 (
    echo.
    echo 打包失败！
    pause
    exit /b 1
)

echo.
echo ========================================
echo 打包完成！
echo ========================================
echo.
echo 可执行文件位置: dist\地理编码距离计算工具.exe
echo.
echo 注意：
echo 1. 首次运行可能需要几秒钟启动
echo 2. Windows 可能显示安全警告，选择"仍要运行"
echo 3. 如需使用配置文件，将 config.ini 放在 .exe 同目录
echo.
pause



