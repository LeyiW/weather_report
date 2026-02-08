#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
小红书登录测试脚本（无交互式输入）
"""

import sys
import os

# 设置标准输出为UTF-8编码
if sys.platform == 'win32':
    try:
        import io
        if hasattr(sys.stdout, 'buffer'):
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        if hasattr(sys.stderr, 'buffer'):
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fans_scraper import FansScraper

def main():
    """测试小红书登录"""
    print("=" * 60)
    print("小红书登录测试")
    print("=" * 60)
    
    # 创建抓取器
    scraper = FansScraper(config_file="config.json")
    
    # 检查配置
    account = scraper._get_account("xiaohongshu")
    if not account:
        print("\n[错误] 未配置小红书账号")
        return
    
    phone = account.get("phone", "").strip()
    password = account.get("password", "").strip()
    
    if not phone:
        print("\n[错误] 未配置手机号")
        return
    
    if not password:
        print("\n[错误] 未配置密码")
        return
    
    print(f"\n配置的手机号: {phone}")
    print(f"密码: {'*' * len(password)}")
    print(f"启用状态: {account.get('enabled', False)}")
    
    # 测试登录
    print("\n" + "-" * 60)
    print("开始登录测试...")
    print("-" * 60)
    
    login_success = scraper._login_xiaohongshu()
    
    if login_success:
        print("\n" + "=" * 60)
        print("[成功] 登录成功！")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("[失败] 登录失败")
        print("=" * 60)

if __name__ == "__main__":
    main()
