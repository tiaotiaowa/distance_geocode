#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
地理编码和距离计算脚本
使用高德地图API获取地名的经纬度，并计算两点间的直线距离
"""

import requests
import math
import sys
import argparse
import io
import os
import configparser

# 设置标准输出编码为 UTF-8（Windows 兼容）
if sys.platform == 'win32':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except AttributeError:
        # 如果已经是 TextIOWrapper，则跳过
        pass


def get_coordinates_amap(address, api_key=None):
    """
    使用高德地图API获取地名的经纬度
    
    Args:
        address: 地名字符串
        api_key: 高德地图API密钥（可选，如果不提供则使用公开接口）
    
    Returns:
        tuple: (经度, 纬度) 或 None
    """
    # 高德地图地理编码API
    # 注意：生产环境建议使用自己的API key
    # 申请地址：https://console.amap.com/dev/key/app
    
    if api_key:
        url = "https://restapi.amap.com/v3/geocode/geo"
        params = {
            "key": api_key,
            "address": address
        }
    else:
        # 使用公开的测试接口（可能有访问限制）
        # 建议用户申请自己的API key
        print(f"警告: 未提供API key，尝试使用公开接口（可能不稳定）")
        url = "https://restapi.amap.com/v3/geocode/geo"
        params = {
            "key": "demo",  # 演示key，实际使用时请替换
            "address": address
        }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("status") == "1" and data.get("geocodes"):
            location = data["geocodes"][0]["location"]
            lng, lat = map(float, location.split(","))
            return (lng, lat)
        else:
            print(f"错误: 无法获取 '{address}' 的坐标信息")
            if data.get("info"):
                print(f"API返回: {data.get('info')}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return None
    except Exception as e:
        print(f"处理错误: {e}")
        return None


def get_coordinates_nominatim(address):
    """
    使用Nominatim API获取地名的经纬度（备选方案）
    注意：在国内可能访问不稳定
    
    Args:
        address: 地名字符串
    
    Returns:
        tuple: (经度, 纬度) 或 None
    """
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": address,
        "format": "json",
        "limit": 1
    }
    headers = {
        "User-Agent": "Python-Geocode-Script/1.0"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data:
            lat = float(data[0]["lat"])
            lng = float(data[0]["lon"])
            return (lng, lat)
        else:
            return None
    except Exception as e:
        print(f"使用Nominatim API时出错: {e}")
        return None


def load_api_key():
    """
    从多个来源加载 API key，按优先级顺序：
    1. 环境变量 AMAP_API_KEY
    2. 配置文件 config.ini
    3. 返回 None（将使用默认接口）
    
    Returns:
        str: API key 或 None
    """
    # 方案1: 从环境变量读取（最安全，推荐用于生产环境）
    api_key = os.getenv('AMAP_API_KEY')
    if api_key:
        return api_key.strip()
    
    # 方案2: 从配置文件读取
    config_file = 'config.ini'
    if os.path.exists(config_file):
        try:
            config = configparser.ConfigParser()
            config.read(config_file, encoding='utf-8')
            if config.has_section('amap') and config.has_option('amap', 'api_key'):
                api_key = config.get('amap', 'api_key').strip()
                if api_key and api_key != 'YOUR_API_KEY_HERE':
                    return api_key
        except Exception as e:
            print(f"警告: 读取配置文件时出错: {e}")
    
    return None


def haversine_distance(lon1, lat1, lon2, lat2):
    """
    使用Haversine公式计算两点间的直线距离（大圆距离）
    
    Args:
        lon1, lat1: 第一个地点的经度和纬度
        lon2, lat2: 第二个地点的经度和纬度
    
    Returns:
        float: 距离（公里）
    """
    # 地球半径（公里）
    R = 6371.0
    
    # 将角度转换为弧度
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    # Haversine公式
    a = (math.sin(delta_lat / 2) ** 2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) *
         math.sin(delta_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return distance


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="地理编码和距离计算工具 - 计算两个地点之间的直线距离",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python geocode_distance.py 北京 上海
  python geocode_distance.py "北京天安门" "上海外滩" --api-key YOUR_API_KEY
        """
    )
    parser.add_argument("address1", nargs="?", help="第一个地名")
    parser.add_argument("address2", nargs="?", help="第二个地名")
    parser.add_argument("--api-key", "-k", help="高德地图API密钥（可选）")
    
    args = parser.parse_args()
    
    print("=" * 50)
    print("地理编码和距离计算工具")
    print("=" * 50)
    
    # 获取API key（优先级：命令行参数 > 环境变量 > 配置文件）
    api_key = args.api_key
    if not api_key:
        api_key = load_api_key()
        if api_key:
            print("已从配置文件或环境变量加载 API key")
    
    # 获取地名（支持命令行参数或交互式输入）
    if args.address1 and args.address2:
        # 命令行模式
        address1 = args.address1
        address2 = args.address2
    else:
        # 交互式模式
        if not api_key:
            try:
                use_api_key = input("是否使用高德地图API key？(y/n，默认n): ").strip().lower()
                if use_api_key == 'y':
                    api_key = input("请输入您的高德地图API key: ").strip()
                    if not api_key:
                        print("未输入API key，将使用默认接口（可能不稳定）")
            except (EOFError, KeyboardInterrupt):
                print("\n\n提示: 您也可以使用命令行参数运行脚本:")
                print("  python geocode_distance.py <地名1> <地名2> [--api-key YOUR_KEY]")
                sys.exit(0)
        
        try:
            address1 = input("\n请输入第一个地名: ").strip()
            if not address1:
                print("错误: 地名不能为空")
                sys.exit(1)
            
            address2 = input("请输入第二个地名: ").strip()
            if not address2:
                print("错误: 地名不能为空")
                sys.exit(1)
        except (EOFError, KeyboardInterrupt):
            print("\n\n操作已取消")
            sys.exit(0)
    
    print("\n正在获取坐标信息...")
    
    # 获取第一个地点的坐标
    print(f"正在查询: {address1}")
    coords1 = get_coordinates_amap(address1, api_key)
    
    # 如果高德API失败，尝试使用Nominatim（备选）
    if not coords1:
        print(f"尝试使用备选API查询: {address1}")
        coords1 = get_coordinates_nominatim(address1)
    
    if not coords1:
        print(f"无法获取 '{address1}' 的坐标信息")
        sys.exit(1)
    
    print(f"  -> 坐标: 经度 {coords1[0]:.6f}, 纬度 {coords1[1]:.6f}")
    
    # 获取第二个地点的坐标
    print(f"\n正在查询: {address2}")
    coords2 = get_coordinates_amap(address2, api_key)
    
    # 如果高德API失败，尝试使用Nominatim（备选）
    if not coords2:
        print(f"尝试使用备选API查询: {address2}")
        coords2 = get_coordinates_nominatim(address2)
    
    if not coords2:
        print(f"无法获取 '{address2}' 的坐标信息")
        sys.exit(1)
    
    print(f"  -> 坐标: 经度 {coords2[0]:.6f}, 纬度 {coords2[1]:.6f}")
    
    # 计算距离
    print("\n正在计算距离...")
    distance = haversine_distance(coords1[0], coords1[1], coords2[0], coords2[1])
    
    # 输出结果
    print("\n" + "=" * 50)
    print("计算结果")
    print("=" * 50)
    print(f"地点1: {address1}")
    print(f"  坐标: ({coords1[0]:.6f}, {coords1[1]:.6f})")
    print(f"\n地点2: {address2}")
    print(f"  坐标: ({coords2[0]:.6f}, {coords2[1]:.6f})")
    print(f"\n直线距离: {distance:.2f} 公里")
    print("=" * 50)


if __name__ == "__main__":
    main()


