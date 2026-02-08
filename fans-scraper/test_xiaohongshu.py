#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
小红书登录和粉丝数抓取测试脚本
"""

import sys
import os

# 设置标准输出为UTF-8编码，解决Windows控制台编码问题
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
    """测试小红书登录和粉丝数抓取"""
    print("=" * 60)
    print("小红书登录和粉丝数抓取测试")
    print("=" * 60)
    
    # 创建抓取器
    scraper = FansScraper(config_file="config.json")
    
    # 检查配置
    account = scraper._get_account("xiaohongshu")
    if not account:
        print("\n[错误] 未配置小红书账号")
        print("请在 config.json 中配置:")
        print('  "xiaohongshu": {')
        print('    "phone": "你的手机号",')
        print('    "password": "你的密码",')
        print('    "enabled": true')
        print('  }')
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
    print(f"密码: {'*' * len(password)}")  # 隐藏密码显示
    print(f"启用状态: {account.get('enabled', False)}")
    
    # 测试登录
    print("\n" + "-" * 60)
    print("步骤1: 测试登录")
    print("-" * 60)
    
    login_success = scraper._login_xiaohongshu()
    
    if login_success:
        print("\n[成功] 登录成功！")
    else:
        print("\n[失败] 登录失败")
        return
    
    # 测试获取粉丝数
    print("\n" + "-" * 60)
    print("步骤2: 测试获取粉丝数")
    print("-" * 60)
    
    # 可以测试获取自己的粉丝数或其他用户的
    test_username = input("\n请输入要查询的用户名（直接回车测试'雷军'）: ").strip()
    if not test_username:
        test_username = "雷军"
    
    result = scraper.get_xiaohongshu_fans(test_username)
    
    if result:
        print("\n" + "=" * 60)
        print("抓取结果:")
        print("=" * 60)
        import json
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
        if result.get('fans_count'):
            print(f"\n[成功] {test_username} 的粉丝数: {result['formatted']}")
        else:
            print(f"\n[失败] {result.get('error', '未知错误')}")

if __name__ == "__main__":
    main()
