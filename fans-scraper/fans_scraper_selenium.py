#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
使用Selenium的增强版粉丝数抓取脚本
适用于需要JavaScript渲染的页面（抖音、小红书等）
需要安装: pip install selenium beautifulsoup4
需要下载ChromeDriver: https://chromedriver.chromium.org/
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import json
import re
from typing import Optional, Dict


class SeleniumFansScraper:
    """使用Selenium的粉丝数抓取器"""
    
    def __init__(self, headless: bool = False):
        """
        初始化Selenium驱动
        :param headless: 是否使用无头模式
        """
        chrome_options = Options()
        if headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception as e:
            print(f"初始化Chrome驱动失败: {e}")
            print("请确保已安装Chrome浏览器和ChromeDriver")
            print("下载地址: https://chromedriver.chromium.org/")
            raise
    
    def get_weibo_fans_selenium(self, username: str = "雷军") -> Optional[Dict]:
        """使用Selenium获取微博粉丝数"""
        try:
            url = "https://weibo.com/leijun"
            print(f"正在访问微博: {url}")
            
            self.driver.get(url)
            time.sleep(3)  # 等待页面加载
            
            # 尝试多种方式查找粉丝数
            fans_count = None
            
            # 方法1: 查找包含"粉丝"的元素
            try:
                # 等待页面加载
                wait = WebDriverWait(self.driver, 10)
                
                # 查找粉丝数元素（微博页面结构可能变化，需要根据实际情况调整）
                fans_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), '粉丝')]")
                
                for element in fans_elements:
                    text = element.text
                    # 提取数字
                    match = re.search(r'粉丝[：:]\s*(\d+)', text)
                    if match:
                        fans_count = int(match.group(1))
                        break
                
                # 方法2: 查找特定的class或id
                if fans_count is None:
                    try:
                        fans_element = self.driver.find_element(By.CSS_SELECTOR, "[class*='fans'], [id*='fans']")
                        text = fans_element.text
                        numbers = re.findall(r'\d+', text)
                        if numbers:
                            fans_count = int(numbers[0])
                    except:
                        pass
                
            except Exception as e:
                print(f"解析微博页面时出错: {e}")
            
            if fans_count:
                return {
                    'platform': '微博',
                    'username': username,
                    'fans_count': fans_count,
                    'formatted': self._format_number(fans_count),
                    'url': url
                }
            else:
                # 可能需要登录，返回提示
                return {
                    'platform': '微博',
                    'username': username,
                    'fans_count': None,
                    'error': '无法提取粉丝数，可能需要登录',
                    'url': url,
                    'note': '请先登录微博账号'
                }
                
        except Exception as e:
            print(f"抓取微博粉丝数时出错: {str(e)}")
            return {
                'platform': '微博',
                'username': username,
                'fans_count': None,
                'error': str(e)
            }
    
    def get_douyin_fans_selenium(self, username: str = "雷军") -> Optional[Dict]:
        """使用Selenium获取抖音粉丝数"""
        try:
            # 抖音搜索页面
            search_url = "https://www.douyin.com/search/雷军"
            print(f"正在访问抖音: {search_url}")
            
            self.driver.get(search_url)
            time.sleep(5)  # 等待页面加载
            
            # 抖音需要登录才能查看详细信息
            # 这里提供基础框架
            
            return {
                'platform': '抖音',
                'username': username,
                'fans_count': None,
                'error': '抖音需要登录，且需要处理复杂的反爬虫机制',
                'note': '建议使用抖音开放平台API或第三方数据服务'
            }
            
        except Exception as e:
            print(f"抓取抖音粉丝数时出错: {str(e)}")
            return {
                'platform': '抖音',
                'username': username,
                'fans_count': None,
                'error': str(e)
            }
    
    def get_xiaohongshu_fans_selenium(self, username: str = "雷军") -> Optional[Dict]:
        """使用Selenium获取小红书粉丝数"""
        try:
            # 小红书搜索
            search_url = "https://www.xiaohongshu.com/search_result?keyword=雷军"
            print(f"正在访问小红书: {search_url}")
            
            self.driver.get(search_url)
            time.sleep(5)
            
            # 小红书也需要登录
            return {
                'platform': '小红书',
                'username': username,
                'fans_count': None,
                'error': '小红书需要登录才能查看用户详细信息',
                'note': '请先登录小红书账号'
            }
            
        except Exception as e:
            print(f"抓取小红书粉丝数时出错: {str(e)}")
            return {
                'platform': '小红书',
                'username': username,
                'fans_count': None,
                'error': str(e)
            }
    
    def get_all_fans(self, username: str = "雷军") -> Dict:
        """获取所有平台的粉丝数"""
        results = {
            'username': username,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'platforms': {}
        }
        
        print(f"\n开始抓取 {username} 的粉丝数 (使用Selenium)...")
        print("=" * 50)
        
        # 微博
        print("\n[1/3] 抓取微博粉丝数...")
        weibo_result = self.get_weibo_fans_selenium(username)
        if weibo_result:
            results['platforms']['weibo'] = weibo_result
            if weibo_result.get('fans_count'):
                print(f"✓ 微博粉丝数: {weibo_result['formatted']}")
            else:
                print(f"✗ 微博: {weibo_result.get('error', '获取失败')}")
        
        time.sleep(2)
        
        # 抖音
        print("\n[2/3] 抓取抖音粉丝数...")
        douyin_result = self.get_douyin_fans_selenium(username)
        if douyin_result:
            results['platforms']['douyin'] = douyin_result
            if douyin_result.get('fans_count'):
                print(f"✓ 抖音粉丝数: {douyin_result['formatted']}")
            else:
                print(f"✗ 抖音: {douyin_result.get('error', '获取失败')}")
        
        time.sleep(2)
        
        # 小红书
        print("\n[3/3] 抓取小红书粉丝数...")
        xhs_result = self.get_xiaohongshu_fans_selenium(username)
        if xhs_result:
            results['platforms']['xiaohongshu'] = xhs_result
            if xhs_result.get('fans_count'):
                print(f"✓ 小红书粉丝数: {xhs_result['formatted']}")
            else:
                print(f"✗ 小红书: {xhs_result.get('error', '获取失败')}")
        
        return results
    
    @staticmethod
    def _format_number(num: int) -> str:
        """格式化数字"""
        if num is None:
            return "N/A"
        if num >= 10000:
            return f"{num/10000:.2f}万"
        return f"{num:,}"
    
    def close(self):
        """关闭浏览器"""
        if hasattr(self, 'driver'):
            self.driver.quit()


def main():
    """主函数"""
    scraper = None
    try:
        # 使用有头模式，方便调试
        scraper = SeleniumFansScraper(headless=False)
        
        # 抓取雷军的粉丝数
        results = scraper.get_all_fans("雷军")
        
        # 打印结果
        print("\n" + "=" * 50)
        print("抓取结果汇总:")
        print("=" * 50)
        print(json.dumps(results, ensure_ascii=False, indent=2))
        
        # 保存到文件
        output_file = "fans_result_selenium.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n结果已保存到: {output_file}")
        
    except Exception as e:
        print(f"运行出错: {e}")
    finally:
        if scraper:
            scraper.close()


if __name__ == "__main__":
    main()
