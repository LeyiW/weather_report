#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
雷军粉丝数抓取脚本
支持抓取抖音、微博、小红书的粉丝数
"""

import sys
import io

# 设置标准输出为UTF-8编码，解决Windows控制台编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import requests
import json
import re
import time
import os
from typing import Optional, Dict
from urllib.parse import quote

try:
    import browser_cookie3
    BROWSER_COOKIE_AVAILABLE = True
except ImportError:
    BROWSER_COOKIE_AVAILABLE = False
    print("[警告] browser-cookie3 未安装，无法读取Chrome cookie。请运行: pip install browser-cookie3 pycryptodome")


class FansScraper:
    """粉丝数抓取器"""
    
    def __init__(self, config_file: str = "config.json"):
        """
        初始化抓取器
        :param config_file: 配置文件路径
        """
        self.config = self._load_config(config_file)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 从Chrome加载cookie
        self._load_chrome_cookies()
    
    def _load_config(self, config_file: str) -> Dict:
        """加载配置文件"""
        config_path = os.path.join(os.path.dirname(__file__), config_file)
        
        if not os.path.exists(config_path):
            print(f"警告: 配置文件 {config_file} 不存在，使用默认配置")
            return {
                "accounts": {
                    "weibo": {"username": "", "password": "", "enabled": False},
                    "douyin": {"username": "", "password": "", "enabled": False},
                    "xiaohongshu": {"username": "", "password": "", "enabled": False}
                },
                "settings": {"request_delay": 2, "timeout": 10, "headless": False}
            }
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print(f"已加载配置文件: {config_file}")
            return config
        except Exception as e:
            print(f"加载配置文件失败: {e}，使用默认配置")
            return {
                "accounts": {
                    "weibo": {"username": "", "password": "", "enabled": False},
                    "douyin": {"username": "", "password": "", "enabled": False},
                    "xiaohongshu": {"username": "", "password": "", "enabled": False}
                },
                "settings": {"request_delay": 2, "timeout": 10, "headless": False}
            }
    
    def _load_chrome_cookies(self):
        """从Chrome浏览器加载小红书cookie"""
        # 优先尝试使用undetected-chromedriver（更可靠）
        USE_UC = False
        USE_SELENIUM = False
        
        try:
            import undetected_chromedriver as uc
            USE_UC = True
            print("[调试] undetected-chromedriver导入成功")
        except ImportError as e:
            print(f"[调试] undetected-chromedriver导入失败: {e}")
            USE_UC = False
        
        if not USE_UC:
            try:
                from selenium import webdriver
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service
                USE_SELENIUM = True
                print("[调试] 标准Selenium导入成功")
            except ImportError as e:
                print(f"[调试] Selenium导入失败: {e}")
                USE_SELENIUM = False
        
        print(f"[调试] USE_UC={USE_UC}, USE_SELENIUM={USE_SELENIUM}")
        
        if USE_UC:
            print("正在使用undetected-chromedriver...")
            try:
                import os
                
                # 方法1: 使用Chrome DevTools Protocol直接获取cookie（不需要ChromeDriver）
                try:
                    print("[调试] 尝试通过Chrome DevTools Protocol获取cookie（端口9222）...")
                    import urllib.request
                    import json
                    
                    # 获取所有标签页
                    try:
                        with urllib.request.urlopen("http://127.0.0.1:9222/json") as response:
                            tabs = json.loads(response.read().decode())
                            if not tabs:
                                raise Exception("未找到Chrome标签页")
                    except Exception as e:
                        print(f"[错误] 无法连接到Chrome调试端口: {e}")
                        print("\n" + "="*60)
                        print("请先手动启动Chrome调试模式：")
                        print('运行命令: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port=9222 --remote-allow-origins=* --user-data-dir="C:\\temp\\chrome_debug"')
                        print("然后在Chrome中登录小红书，再重新运行此脚本")
                        print("="*60 + "\n")
                        raise
                    
                    # 使用第一个标签页的WebSocket URL
                    ws_url = tabs[0].get('webSocketDebuggerUrl')
                    if not ws_url:
                        raise Exception("无法获取WebSocket URL")
                    
                    # 通过CDP获取cookie
                    import websocket
                    import uuid
                    
                    ws = websocket.create_connection(ws_url.replace('ws://', 'ws://'))
                    request_id = str(uuid.uuid4())
                    
                    # 发送获取cookie的命令
                    cmd = {
                        "id": 1,
                        "method": "Network.getAllCookies",
                        "params": {}
                    }
                    ws.send(json.dumps(cmd))
                    result = json.loads(ws.recv())
                    ws.close()
                    
                    if result.get('result') and result['result'].get('cookies'):
                        cookies = result['result']['cookies']
                        cookie_count = 0
                        cookie_names = []
                        for cookie in cookies:
                            domain = cookie.get('domain', '')
                            if 'xiaohongshu' in domain:
                                self.session.cookies.set(
                                    cookie['name'],
                                    cookie['value'],
                                    domain=domain
                                )
                                cookie_count += 1
                                if len(cookie_names) < 10:
                                    cookie_names.append(cookie['name'])
                        
                        if cookie_count > 0:
                            print(f"[成功] 通过CDP获取了 {cookie_count} 个小红书cookie")
                            print(f"[调试] Cookie名称: {', '.join(cookie_names[:5])}")
                            return
                        else:
                            print("[警告] 未找到小红书cookie，请确保已登录小红书")
                    else:
                        print("[警告] 无法获取cookie")
                        
                except ImportError as ie:
                    print(f"[错误] 缺少websocket-client库: {ie}")
                    print("[提示] 请运行: pip install websocket-client")
                    raise
                except Exception as e1:
                    print(f"[提示] CDP方法失败: {e1}")
                    print("[提示] 请确保Chrome已启动调试模式（端口9222）")
                    raise
                    
                    # 方法2: 直接启动Chrome（使用用户数据目录）
                    user_data_dir = os.path.join(os.getenv('LOCALAPPDATA', ''), 'Google', 'Chrome', 'User Data')
                    
                    options = uc.ChromeOptions()
                    if os.path.exists(user_data_dir):
                        print(f"[调试] 使用用户数据目录: {user_data_dir}")
                        # 注意：如果Chrome正在运行，不能使用相同的用户数据目录
                        # 创建一个临时目录或使用不同的profile
                        temp_profile = os.path.join(os.getenv('TEMP', ''), 'chrome_scraper_profile')
                        if not os.path.exists(temp_profile):
                            os.makedirs(temp_profile)
                        options.add_argument(f'--user-data-dir={temp_profile}')
                        print("[提示] 由于Chrome可能正在运行，使用临时profile")
                        print("[提示] 如果Chrome窗口打开，请在浏览器中登录小红书")
                    else:
                        print("[调试] 未找到用户数据目录，使用默认配置")
                    
                    print("[调试] 正在启动Chrome（这可能需要一些时间，请耐心等待）...")
                    driver = uc.Chrome(options=options, version_main=None, use_subprocess=True)
                    print("[成功] Chrome已启动")
                
                try:
                    print("正在访问小红书...")
                    driver.get("https://www.xiaohongshu.com")
                    time.sleep(3)  # 等待页面加载
                    
                    # 检查是否需要登录
                    if "登录" in driver.title or "login" in driver.current_url.lower():
                        print("\n" + "="*50)
                        print("请在打开的Chrome窗口中登录小红书")
                        print("登录完成后，按回车键继续...")
                        print("="*50)
                        input()
                        driver.get("https://www.xiaohongshu.com")
                        time.sleep(2)
                    
                    # 获取所有cookie
                    cookies = driver.get_cookies()
                    
                    cookie_count = 0
                    cookie_names = []
                    for cookie in cookies:
                        try:
                            domain = cookie.get('domain', '')
                            if 'xiaohongshu' in domain:
                                self.session.cookies.set(
                                    cookie['name'], 
                                    cookie['value'], 
                                    domain=domain
                                )
                                cookie_count += 1
                                if len(cookie_names) < 10:
                                    cookie_names.append(cookie['name'])
                        except Exception as e:
                            continue
                    
                    if cookie_count > 0:
                        print(f"[成功] 从Chrome加载了 {cookie_count} 个小红书cookie")
                        print(f"[调试] Cookie名称: {', '.join(cookie_names[:5])}")
                    else:
                        print("[警告] 未找到小红书cookie")
                    
                    # 保持浏览器打开一段时间，让用户看到
                    print("[提示] Chrome窗口将保持打开5秒...")
                    time.sleep(5)
                    driver.quit()
                    return
                    
                except Exception as e:
                    print(f"[错误] 获取cookie时出错: {e}")
                    if driver:
                        try:
                            driver.quit()
                        except:
                            pass
                    raise
                    
            except Exception as e:
                print(f"[错误] undetected-chromedriver失败: {e}")
                if USE_SELENIUM:
                    print("尝试使用标准Selenium...")
                else:
                    raise
        
        # 备用方法: 使用标准Selenium
        if USE_SELENIUM:
            print("正在尝试使用Selenium获取Chrome cookie...")
            
            driver = None
            service = None  # 初始化service变量
            
            try:
                # 方法1: 尝试连接到运行中的Chrome（使用远程调试端口）
                try:
                    chrome_options = Options()
                    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
                    driver = webdriver.Chrome(options=chrome_options)
                    print("[成功] 已连接到运行中的Chrome（调试模式）")
                except Exception as e1:
                    print(f"[提示] 无法连接到运行中的Chrome: {e1}")
                    print("尝试直接启动Chrome并使用用户数据...")
                    
                    # 方法2: 直接启动Chrome（使用用户数据目录，保留登录状态）
                    chrome_options = Options()
                    import os
                    user_data_dir = os.path.join(os.getenv('LOCALAPPDATA', ''), 'Google', 'Chrome', 'User Data')
                    if os.path.exists(user_data_dir):
                        chrome_options.add_argument(f'--user-data-dir={user_data_dir}')
                        chrome_options.add_argument('--profile-directory=Default')
                        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
                        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                        chrome_options.add_experimental_option('useAutomationExtension', False)
                        chrome_options.add_argument('--no-sandbox')
                        chrome_options.add_argument('--disable-dev-shm-usage')
                    
                    try:
                        driver = webdriver.Chrome(options=chrome_options)
                        print("[成功] 已启动Chrome（使用用户数据）")
                    except Exception as e2:
                        print(f"[错误] 无法启动Chrome: {e2}")
                        print("提示: 请确保已安装Chrome浏览器")
                        print("如果Chrome正在运行，请先关闭Chrome，或使用调试模式:")
                        print('  启动Chrome: chrome.exe --remote-debugging-port=9222 --user-data-dir="C:\\temp\\chrome_debug"')
                        raise
                
                if driver:
                    try:
                        # 访问小红书
                        print("正在访问小红书...")
                        driver.get("https://www.xiaohongshu.com")
                        time.sleep(2)  # 等待页面加载
                        
                        # 获取所有cookie
                        cookies = driver.get_cookies()
                        
                        cookie_count = 0
                        cookie_names = []
                        for cookie in cookies:
                            try:
                                domain = cookie.get('domain', '')
                                if 'xiaohongshu' in domain:
                                    self.session.cookies.set(
                                        cookie['name'], 
                                        cookie['value'], 
                                        domain=domain
                                    )
                                    cookie_count += 1
                                    if len(cookie_names) < 10:
                                        cookie_names.append(cookie['name'])
                            except Exception as e:
                                continue
                        
                        if cookie_count > 0:
                            print(f"[成功] 从Chrome加载了 {cookie_count} 个小红书cookie")
                            print(f"[调试] Cookie名称: {', '.join(cookie_names)}")
                        else:
                            print("[警告] 未找到小红书cookie")
                            print("提示: 请在浏览器中登录小红书，然后重新运行脚本")
                        
                    finally:
                        # 不关闭浏览器，保持登录状态
                        # driver.quit()
                        pass
            except Exception as e:
                print(f"[提示] Selenium方法失败: {e}")
                import traceback
                traceback.print_exc()
        
        # 备用方法: 使用browser_cookie3
        if not BROWSER_COOKIE_AVAILABLE:
            print("[提示] browser-cookie3 未安装，跳过Chrome cookie加载")
            return
        
        try:
            print("正在从Chrome cookie数据库加载cookie...")
            
            # 尝试多种方式获取cookie
            cookies = None
            error_msg = None
            
            # 方法1: 直接获取（Chrome未运行时）
            try:
                cookies = list(browser_cookie3.chrome(domain_name='xiaohongshu.com'))
                if cookies:
                    print("[成功] 方法1: 直接从Chrome读取cookie成功")
            except Exception as e1:
                error_msg = str(e1)
                print(f"[调试] 方法1失败: {error_msg}")
                
                # 方法2: 尝试从所有cookie中筛选（Chrome运行时可能可以）
                try:
                    all_cookies = list(browser_cookie3.chrome())
                    cookies = [c for c in all_cookies if 'xiaohongshu' in c.domain or 'xiaohongshu.com' in c.domain]
                    if cookies:
                        print("[成功] 方法2: 从所有cookie中筛选成功")
                except Exception as e2:
                    print(f"[调试] 方法2失败: {e2}")
            
            if cookies:
                cookie_count = 0
                cookie_names = []
                for cookie in cookies:
                    try:
                        # 设置cookie，支持多种domain格式
                        domain = cookie.domain
                        if not domain.startswith('.'):
                            domain = '.' + domain
                        self.session.cookies.set(cookie.name, cookie.value, domain=domain)
                        cookie_count += 1
                        if len(cookie_names) < 5:
                            cookie_names.append(cookie.name)
                    except Exception as e:
                        print(f"[调试] 设置cookie失败 {cookie.name}: {e}")
                        continue
                
                if cookie_count > 0:
                    print(f"[成功] 已加载 {cookie_count} 个小红书cookie")
                    print(f"[调试] Cookie名称示例: {', '.join(cookie_names)}")
                else:
                    print("[警告] 未找到小红书cookie，请确保Chrome已登录小红书")
            else:
                print(f"[警告] 无法获取cookie")
                if "decryption" in error_msg.lower() or "key" in error_msg.lower():
                    print("提示: Windows Chrome cookie加密问题，请尝试:")
                    print("  1. 使用Selenium方法（推荐）:")
                    print('     启动Chrome: chrome.exe --remote-debugging-port=9222 --user-data-dir="C:\\temp\\chrome_debug"')
                    print("  2. 或关闭Chrome后重试")
                    print("  3. 或使用Chrome扩展导出cookie")
                else:
                    print("提示: 如果Chrome正在运行，请先关闭Chrome浏览器")
                
        except Exception as e:
            print(f"[警告] 加载Chrome cookie失败: {e}")
            import traceback
            traceback.print_exc()
            print("\n提示: 推荐使用Selenium方法，启动Chrome时添加参数:")
            print('  chrome.exe --remote-debugging-port=9222 --user-data-dir="C:\\temp\\chrome_debug"')
    
    def _get_account(self, platform: str) -> Optional[Dict]:
        """获取指定平台的账号信息（已废弃，现在使用Chrome cookie）"""
        # 小红书现在使用Chrome cookie，不再需要配置文件中的账号密码
        return None
    
    def _login_weibo(self) -> bool:
        """登录微博"""
        account = self._get_account("weibo")
        if not account:
            return False
        
        try:
            print("正在尝试登录微博...")
            # 这里可以添加微博登录逻辑
            # 微博登录通常需要处理验证码等，这里提供框架
            login_url = "https://passport.weibo.cn/sso/login"
            # 实际登录逻辑需要根据微博的登录接口实现
            print(f"使用账号: {account['username']} 登录微博")
            return True
        except Exception as e:
            print(f"微博登录失败: {e}")
            return False
    
    def get_weibo_fans(self, username: str = "雷军") -> Optional[Dict]:
        """
        获取微博粉丝数
        雷军微博: https://weibo.com/leijun
        """
        try:
            # 如果配置了账号，尝试登录
            account = self._get_account("weibo")
            if account:
                self._login_weibo()
            
            # 微博用户主页URL
            url = "https://weibo.com/leijun"
            
            timeout = self.config.get("settings", {}).get("timeout", 10)
            print(f"正在抓取微博粉丝数: {url}")
            response = self.session.get(url, timeout=timeout)
            
            if response.status_code != 200:
                print(f"微博请求失败，状态码: {response.status_code}")
                return None
            
            # 尝试从页面中提取粉丝数
            # 微博的粉丝数通常在页面源码中
            html = response.text
            
            # 方法1: 查找粉丝数模式 (可能在script标签中)
            fans_patterns = [
                r'"followers_count":(\d+)',
                r'粉丝[：:]\s*(\d+)',
                r'followers["\']?\s*[:：]\s*["\']?(\d+)',
                r'粉丝数["\']?\s*[:：]\s*["\']?(\d+)',
            ]
            
            fans_count = None
            for pattern in fans_patterns:
                match = re.search(pattern, html, re.IGNORECASE)
                if match:
                    try:
                        fans_count = int(match.group(1))
                        break
                    except:
                        continue
            
            # 方法2: 尝试使用微博API (需要登录token，这里提供基础框架)
            if fans_count is None:
                # 可以尝试访问用户信息API
                api_url = "https://m.weibo.cn/api/container/getIndex"
                params = {
                    'type': 'uid',
                    'value': '1191965272'  # 雷军的UID
                }
                try:
                    api_response = self.session.get(api_url, params=params, timeout=10)
                    if api_response.status_code == 200:
                        data = api_response.json()
                        if 'data' in data and 'userInfo' in data['data']:
                            fans_count = data['data']['userInfo'].get('followers_count')
                except:
                    pass
            
            if fans_count:
                return {
                    'platform': '微博',
                    'username': username,
                    'fans_count': fans_count,
                    'formatted': self._format_number(fans_count),
                    'url': url
                }
            else:
                print("未能从微博页面提取粉丝数，可能需要登录或页面结构已变化")
                return {
                    'platform': '微博',
                    'username': username,
                    'fans_count': None,
                    'error': '无法提取粉丝数，可能需要登录或使用API token',
                    'url': url
                }
                
        except Exception as e:
            print(f"抓取微博粉丝数时出错: {str(e)}")
            return {
                'platform': '微博',
                'username': username,
                'fans_count': None,
                'error': str(e)
            }
    
    def _login_douyin(self) -> bool:
        """登录抖音"""
        account = self._get_account("douyin")
        if not account:
            return False
        
        try:
            print("正在尝试登录抖音...")
            print(f"使用账号: {account['username']} 登录抖音")
            # 抖音登录逻辑需要处理加密参数，这里提供框架
            return True
        except Exception as e:
            print(f"抖音登录失败: {e}")
            return False
    
    def get_douyin_fans(self, username: str = "雷军") -> Optional[Dict]:
        """
        获取抖音粉丝数
        抖音抓取相对复杂，需要处理加密和反爬虫
        """
        try:
            # 如果配置了账号，尝试登录
            account = self._get_account("douyin")
            if account:
                self._login_douyin()
            
            # 雷军抖音账号信息
            # 抖音的抓取需要处理加密参数，这里提供基础框架
            print(f"正在抓取抖音粉丝数...")
            
            # 方法1: 尝试通过搜索获取
            search_url = "https://www.douyin.com/search/雷军"
            response = self.session.get(search_url, timeout=10)
            
            if response.status_code != 200:
                print(f"抖音请求失败，状态码: {response.status_code}")
            
            # 抖音有严格的反爬虫机制，通常需要：
            # 1. 登录cookie
            # 2. 加密参数 (signature, _signature等)
            # 3. 动态token
            
            # 这里提供一个使用抖音开放API的示例框架
            # 实际使用时可能需要使用selenium或购买API服务
            
            return {
                'platform': '抖音',
                'username': username,
                'fans_count': None,
                'error': '抖音需要登录cookie和加密参数，建议使用selenium或官方API',
                'note': '可以使用selenium自动化浏览器来获取，或使用第三方API服务'
            }
            
        except Exception as e:
            print(f"抓取抖音粉丝数时出错: {str(e)}")
            return {
                'platform': '抖音',
                'username': username,
                'fans_count': None,
                'error': str(e)
            }
    
    def _login_xiaohongshu(self) -> bool:
        """登录小红书（手机号+密码）"""
        account = self._get_account("xiaohongshu")
        if not account:
            return False
        
        phone = account.get("phone", "").strip()
        password = account.get("password", "").strip()
        
        if not phone:
            print("[错误] 未配置手机号")
            return False
        
        if not password:
            print("[错误] 未配置密码")
            return False
        
        try:
            print(f"\n正在尝试登录小红书...")
            print(f"手机号: {phone}")
            
            # 小红书登录API - 尝试多个可能的端点
            # 先访问登录页面获取必要的cookie和token
            login_page_url = "https://www.xiaohongshu.com/login"
            self.session.get(login_page_url, timeout=timeout)
            
            # 尝试不同的登录API端点
            login_urls = [
                "https://edith.xiaohongshu.com/api/sns/web/v1/user/passport/login",
                "https://edith.xiaohongshu.com/api/sns/web/v1/user/passport/login_by_password",
                "https://edith.xiaohongshu.com/api/sns/web/v1/user/login_by_password",
                "https://edith.xiaohongshu.com/api/sns/web/v1/user/passport/login_with_password",
            ]
            
            headers = {
                'Content-Type': 'application/json;charset=UTF-8',
                'Origin': 'https://www.xiaohongshu.com',
                'Referer': 'https://www.xiaohongshu.com/login',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
            }
            
            # 小红书密码登录payload - 尝试不同的参数格式
            payloads = [
                {
                    "mobile": phone,
                    "password": password,
                    "mobile_prefix": "+86"
                },
                {
                    "phone": phone,
                    "password": password,
                    "zone": "+86"
                },
                {
                    "mobile": phone,
                    "password": password,
                    "zone": "+86",
                    "type": "mobile"
                }
            ]
            
            # 尝试不同的URL和payload组合
            login_success = False
            for login_url in login_urls:
                for payload in payloads:
                    print(f"[调试] 尝试登录URL: {login_url}")
                    print(f"[调试] 请求Payload: {json.dumps(payload, ensure_ascii=False)}")
                    
                    response = self.session.post(login_url, json=payload, headers=headers, timeout=timeout)
                    
                    print(f"[调试] 响应状态码: {response.status_code}")
                    print(f"[调试] 响应内容: {response.text[:500]}")
                    
                    if response.status_code == 200:
                        try:
                            result = response.json()
                            print(f"[调试] 解析后的结果: {json.dumps(result, ensure_ascii=False, indent=2)[:500]}")
                            
                            # 检查登录是否成功
                            if result.get("success") or result.get("code") == 0 or result.get("success") == True:
                                # 保存登录后的cookie
                                cookies = response.cookies
                                if cookies:
                                    print("[成功] 登录成功！")
                                    # 保存cookie到session
                                    for cookie in cookies:
                                        self.session.cookies.set(cookie.name, cookie.value, domain=cookie.domain)
                                    login_success = True
                                    break
                                else:
                                    # 尝试从响应中获取token
                                    data = result.get("data", {})
                                    if data.get("token") or data.get("access_token"):
                                        print("[成功] 登录成功！")
                                        # 将token添加到headers
                                        token = data.get("token") or data.get("access_token")
                                        self.session.headers.update({
                                            'Authorization': f'Bearer {token}',
                                            'X-Sign': data.get("sign", ""),
                                            'X-T': data.get("t", "")
                                        })
                                        login_success = True
                                        break
                            
                            # 如果返回200但登录失败，检查错误信息
                            if not login_success:
                                error_msg = result.get("msg") or result.get("message") or result.get("error") or "未知错误"
                                print(f"[调试] 登录失败: {error_msg}")
                                # 如果是密码错误，不再尝试其他组合
                                if "密码" in error_msg or "password" in error_msg.lower() or "错误" in error_msg:
                                    print("密码或账号错误，停止尝试")
                                    return False
                                
                        except Exception as e:
                            print(f"[调试] 解析响应失败: {e}")
                            continue
                    
                    if login_success:
                        break
                
                if login_success:
                    break
            
            if not login_success:
                print(f"[失败] 所有登录尝试都失败了，可能是API端点已变更或需要其他认证方式")
                return False
            
            return True
                
        except Exception as e:
            print(f"登录小红书时出错: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _get_fans_by_cdp(self, username: str = "雷军") -> Optional[Dict]:
        """使用Chrome DevTools Protocol执行JavaScript获取粉丝数"""
        try:
            import urllib.request
            import json
            import websocket
            
            # 获取Chrome标签页
            with urllib.request.urlopen("http://127.0.0.1:9222/json") as response:
                tabs = json.loads(response.read().decode())
                if not tabs:
                    return {'platform': '小红书', 'username': username, 'fans_count': None, 'error': '未找到Chrome标签页'}
                
                ws_url = tabs[0].get('webSocketDebuggerUrl')
                if not ws_url:
                    return {'platform': '小红书', 'username': username, 'fans_count': None, 'error': '无法获取WebSocket URL'}
            
            # 连接到Chrome
            ws = websocket.create_connection(ws_url)
            
            # 导航到搜索页面
            navigate_cmd = {
                "id": 1,
                "method": "Page.navigate",
                "params": {"url": f"https://www.xiaohongshu.com/search_result?keyword={quote(username)}"}
            }
            ws.send(json.dumps(navigate_cmd))
            ws.recv()  # 等待导航完成
            time.sleep(3)  # 等待页面加载
            
            # 执行JavaScript获取用户信息（更全面的搜索）
            script_cmd = {
                "id": 2,
                "method": "Runtime.evaluate",
                "params": {
                    "expression": """
                    (function() {
                        // 方法1: 尝试从搜索结果中提取
                        const searchResults = document.querySelectorAll('[class*="user"], [class*="User"], [class*="search"], [class*="result"]');
                        for (let elem of searchResults) {
                            const text = elem.innerText || elem.textContent || '';
                            // 匹配粉丝数：数字+万/千+粉丝
                            const match = text.match(/(\\d+(?:\\.\\d+)?)\\s*[万千]?\\s*粉丝/);
                            if (match) {
                                let num = parseFloat(match[1]);
                                if (text.includes('万')) num *= 10000;
                                else if (text.includes('千')) num *= 1000;
                                return {fans: Math.floor(num), text: text.substring(0, 100)};
                            }
                        }
                        
                        // 方法2: 尝试从页面JSON数据中提取
                        const scripts = document.querySelectorAll('script');
                        for (let script of scripts) {
                            const content = script.textContent || '';
                            if (content.includes('fans') || content.includes('followed')) {
                                try {
                                    const jsonMatch = content.match(/\\{[^}]*"fans[^}]*\\}/);
                                    if (jsonMatch) {
                                        const data = JSON.parse(jsonMatch[0]);
                                        if (data.fans || data.followed_count) {
                                            return {fans: data.fans || data.followed_count, source: 'json'};
                                        }
                                    }
                                } catch(e) {}
                            }
                        }
                        
                        return {error: '未找到粉丝数据', pageText: document.body.innerText.substring(0, 500)};
                    })()
                    """
                }
            }
            ws.send(json.dumps(script_cmd))
            result = json.loads(ws.recv())
            ws.close()
            
            if result.get('result') and result['result'].get('value'):
                value = result['result']['value']
                if value and value.get('fans'):
                    fans_count = int(value['fans'])
                    return {
                        'platform': '小红书',
                        'username': username,
                        'fans_count': fans_count,
                        'formatted': self._format_number(fans_count),
                        'method': 'cdp_js'
                    }
            
            return {
                'platform': '小红书',
                'username': username,
                'fans_count': None,
                'error': '无法从页面中提取粉丝数',
                'note': '页面结构可能已变更'
            }
            
        except Exception as e:
            return {
                'platform': '小红书',
                'username': username,
                'fans_count': None,
                'error': f'CDP方法失败: {str(e)}'
            }
    
    def get_xiaohongshu_fans(self, username: str = "雷军") -> Optional[Dict]:
        """
        获取小红书粉丝数
        小红书: https://www.xiaohongshu.com/user/profile/...
        """
        try:
            print(f"正在抓取 {username} 的小红书粉丝数...")
            print("使用Chrome浏览器中的cookie进行认证...")
            
            # 验证cookie是否有效（通过检查cookie数量）
            cookie_count = len(self.session.cookies)
            if cookie_count > 0:
                print(f"[信息] 已加载 {cookie_count} 个cookie")
            else:
                print("[警告] 未找到cookie，请确保Chrome已登录小红书")
            
            # 方法1: 通过搜索获取用户信息 - 尝试多个可能的API端点
            search_urls = [
                "https://edith.xiaohongshu.com/api/sns/web/v1/search/users",
                "https://edith.xiaohongshu.com/api/sns/web/v1/search/user",
                "https://edith.xiaohongshu.com/api/sns/web/v1/user/search",
            ]
            
            headers = {
                'Content-Type': 'application/json;charset=UTF-8',
                'Origin': 'https://www.xiaohongshu.com',
                'Referer': f'https://www.xiaohongshu.com/search_result?keyword={quote(username)}',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
            }
            
            params = {
                'keyword': username,
                'page': 1,
                'page_size': 20
            }
            
            timeout = self.config.get("settings", {}).get("timeout", 10)
            
            # 尝试不同的API端点
            response = None
            for search_url in search_urls:
                print(f"[调试] 尝试搜索API: {search_url}")
                try:
                    response = self.session.get(search_url, params=params, headers=headers, timeout=timeout)
                    print(f"[调试] 响应状态码: {response.status_code}")
                    
                    if response.status_code == 200:
                        print(f"[成功] 找到可用的API端点: {search_url}")
                        break
                    elif response.status_code != 404:
                        print(f"[调试] 响应内容: {response.text[:200]}")
                except Exception as e:
                    print(f"[调试] 请求失败: {e}")
                    continue
            
            if not response or response.status_code != 200:
                # 如果所有API都失败，使用CDP执行JavaScript获取数据
                print("[调试] 所有搜索API都失败，尝试使用CDP执行JavaScript...")
                return self._get_fans_by_cdp(username)
            
            if response.status_code == 200:
                result = response.json()
                
                # 解析搜索结果
                if result.get("success") or result.get("code") == 0:
                    users = result.get("data", {}).get("users", [])
                    
                    # 查找匹配的用户
                    target_user = None
                    for user in users:
                        if user.get("nickname") == username or username in user.get("nickname", ""):
                            target_user = user
                            break
                    
                    if target_user:
                        user_id = target_user.get("user_id") or target_user.get("id")
                        fans_count = target_user.get("followed_count") or target_user.get("fans_count")
                        
                        if fans_count:
                            return {
                                'platform': '小红书',
                                'username': username,
                                'fans_count': int(fans_count),
                                'formatted': self._format_number(int(fans_count)),
                                'user_id': user_id,
                                'url': f"https://www.xiaohongshu.com/user/profile/{user_id}"
                            }
            
            # 方法2: 如果搜索失败，尝试直接访问用户主页（需要用户ID）
            # 这里可以添加更多逻辑
            
            # 如果都失败了
            error_msg = "无法获取粉丝数"
            if response.status_code != 200:
                error_msg = f"请求失败，状态码: {response.status_code}"
                if response.status_code == 401 or response.status_code == 403:
                    error_msg += " (可能需要重新登录Chrome中的小红书，或Chrome正在运行)"
                print(f"[调试] 响应内容: {response.text[:300]}")
            
            return {
                'platform': '小红书',
                'username': username,
                'fans_count': None,
                'error': error_msg,
                'note': '可能需要登录或用户不存在'
            }
            
        except Exception as e:
            print(f"抓取小红书粉丝数时出错: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                'platform': '小红书',
                'username': username,
                'fans_count': None,
                'error': str(e)
            }
    
    def get_all_fans(self, username: str = "雷军") -> Dict:
        """获取小红书粉丝数（仅小红书）"""
        results = {
            'username': username,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'platforms': {}
        }
        
        print(f"\n开始抓取 {username} 的小红书粉丝数...")
        print("=" * 50)
        
        # 仅抓取小红书
        print("\n抓取小红书粉丝数...")
        xhs_result = self.get_xiaohongshu_fans(username)
        if xhs_result:
            results['platforms']['xiaohongshu'] = xhs_result
            if xhs_result.get('fans_count'):
                print(f"[成功] 小红书粉丝数: {xhs_result['formatted']}")
            else:
                print(f"[失败] 小红书: {xhs_result.get('error', '获取失败')}")
        
        return results
    
    @staticmethod
    def _format_number(num: int) -> str:
        """格式化数字，添加千分位"""
        if num is None:
            return "N/A"
        if num >= 10000:
            return f"{num/10000:.2f}万"
        return f"{num:,}"


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='抓取小红书粉丝数脚本')
    parser.add_argument('-c', '--config', default='config.json', help='配置文件路径 (默认: config.json)')
    parser.add_argument('-u', '--username', default='小米雷军', help='要抓取的用户名 (默认: 小米雷军)')
    args = parser.parse_args()
    
    scraper = FansScraper(config_file=args.config)
    
    # 抓取指定用户的粉丝数
    results = scraper.get_all_fans(args.username)
    
    # 打印结果
    print("\n" + "=" * 50)
    print("抓取结果汇总:")
    print("=" * 50)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    
    # 保存到文件
    output_file = "fans_result.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存到: {output_file}")


if __name__ == "__main__":
    main()
