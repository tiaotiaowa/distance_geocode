#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包脚本 - 使用 PyInstaller 打包为可执行文件
"""

import os
import sys
import subprocess

def check_pyinstaller():
    """检查 PyInstaller 是否安装"""
    try:
        import PyInstaller
        print("✓ PyInstaller 已安装")
        return True
    except ImportError:
        print("✗ PyInstaller 未安装")
        return False

def install_pyinstaller():
    """安装 PyInstaller"""
    print("正在安装 PyInstaller...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    print("✓ PyInstaller 安装完成")

def build_gui():
    """打包 GUI 版本"""
    print("\n" + "="*60)
    print("开始打包 GUI 版本...")
    print("="*60)
    
    # Windows 使用分号，Linux/Mac 使用冒号
    separator = ";" if sys.platform == "win32" else ":"
    
    cmd = [
        "pyinstaller",
        "--name=地理编码距离计算工具",
        "--onefile",  # 打包成单个文件
        "--windowed",  # 不显示控制台窗口（GUI应用）
        f"--add-data=config.ini.example{separator}.",  # 包含示例配置文件
        "--hidden-import=PyQt5.QtCore",
        "--hidden-import=PyQt5.QtGui",
        "--hidden-import=PyQt5.QtWidgets",
        "--hidden-import=requests",
        "--hidden-import=configparser",
        "--hidden-import=geocode_distance",  # 导入核心模块
        "geocode_gui.py"
    ]
    
    try:
        subprocess.check_call(cmd)
        print("\n✓ GUI 版本打包完成！")
        print("输出文件: dist/地理编码距离计算工具.exe")
    except subprocess.CalledProcessError as e:
        print(f"\n✗ 打包失败: {e}")
        return False
    return True

def build_cli():
    """打包命令行版本"""
    print("\n" + "="*60)
    print("开始打包命令行版本...")
    print("="*60)
    
    # Windows 使用分号，Linux/Mac 使用冒号
    separator = ";" if sys.platform == "win32" else ":"
    
    cmd = [
        "pyinstaller",
        "--name=地理编码距离计算工具_命令行版",
        "--onefile",  # 打包成单个文件
        "--console",  # 显示控制台窗口
        f"--add-data=config.ini.example{separator}.",  # 包含示例配置文件
        "--hidden-import=requests",
        "--hidden-import=configparser",
        "geocode_distance.py"
    ]
    
    try:
        subprocess.check_call(cmd)
        print("\n✓ 命令行版本打包完成！")
        print("输出文件: dist/地理编码距离计算工具_命令行版.exe")
    except subprocess.CalledProcessError as e:
        print(f"\n✗ 打包失败: {e}")
        return False
    return True

def main():
    """主函数"""
    print("="*60)
    print("Python 项目打包工具")
    print("="*60)
    
    # 检查并安装 PyInstaller
    if not check_pyinstaller():
        install_pyinstaller()
    
    # 选择打包版本
    print("\n请选择要打包的版本：")
    print("1. GUI 版本（推荐）")
    print("2. 命令行版本")
    print("3. 两个版本都打包")
    
    choice = input("\n请输入选择 (1/2/3，默认1): ").strip() or "1"
    
    if choice == "1":
        build_gui()
    elif choice == "2":
        build_cli()
    elif choice == "3":
        build_gui()
        build_cli()
    else:
        print("无效选择，默认打包 GUI 版本")
        build_gui()
    
    print("\n" + "="*60)
    print("打包完成！")
    print("="*60)
    print("\n输出目录: dist/")
    print("构建文件: build/ (可以删除)")
    print("\n注意：")
    print("1. 首次运行 .exe 时，Windows 可能会显示安全警告")
    print("2. 需要将 config.ini 放在 .exe 同目录下（如果使用配置文件）")
    print("3. 或者使用环境变量设置 API key")

if __name__ == "__main__":
    main()

