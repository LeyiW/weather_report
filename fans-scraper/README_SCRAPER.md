# 雷军粉丝数抓取脚本

这个脚本用于抓取雷军在抖音、微博、小红书三个平台的粉丝数。

## 文件说明

1. **fans_scraper.py** - 基础版本，使用 requests 库
   - 轻量级，不需要浏览器驱动
   - 适合简单的页面抓取
   - 对于需要JavaScript渲染的页面可能无法正常工作

2. **fans_scraper_selenium.py** - 增强版本，使用 Selenium
   - 可以处理JavaScript渲染的页面
   - 需要安装Chrome浏览器和ChromeDriver
   - 适合复杂的反爬虫场景

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用Selenium版本需要额外安装

1. **安装Chrome浏览器**（如果还没有）

2. **下载ChromeDriver**
   - 访问: https://chromedriver.chromium.org/
   - 下载与你的Chrome版本匹配的ChromeDriver
   - 将ChromeDriver放到PATH环境变量中，或放在项目目录下

## 配置说明

### 1. 创建配置文件

复制配置模板并填写你的账号信息：

```bash
cp config.json.example config.json
```

### 2. 编辑配置文件

编辑 `config.json` 文件，填写你的账号信息：

```json
{
  "accounts": {
    "weibo": {
      "username": "你的微博账号",
      "password": "你的微博密码",
      "enabled": true
    },
    "douyin": {
      "username": "你的抖音账号",
      "password": "你的抖音密码",
      "enabled": true
    },
    "xiaohongshu": {
      "username": "你的小红书账号",
      "password": "你的小红书密码",
      "enabled": true
    }
  },
  "settings": {
    "request_delay": 2,
    "timeout": 10,
    "headless": false
  }
}
```

**重要提示：**
- `enabled`: 设置为 `true` 才会使用该平台的账号登录
- 如果不需要某个平台，可以设置 `enabled: false` 或留空账号密码
- **不要将 `config.json` 提交到 Git 仓库**（已在 .gitignore 中排除）

## 使用方法

### 基础版本（requests）

```bash
# 使用默认配置
python fans_scraper.py

# 指定配置文件
python fans_scraper.py -c config.json

# 指定要抓取的用户名
python fans_scraper.py -u 雷军

# 同时指定配置和用户名
python fans_scraper.py -c config.json -u 雷军
```

### Selenium版本

```bash
python fans_scraper_selenium.py
```

## 注意事项

1. **配置文件安全**
   - `config.json` 包含敏感信息，不要提交到 Git
   - 已添加到 `.gitignore`，确保不会意外提交
   - 使用 `config.json.example` 作为模板

2. **微博**
   - 在配置文件中启用账号后，脚本会尝试自动登录
   - 可能需要处理验证码
   - 可以尝试访问公开页面获取基础信息

3. **抖音**
   - 有严格的反爬虫机制
   - 需要登录cookie和加密参数
   - 建议使用官方API或第三方数据服务

4. **小红书**
   - 需要登录才能查看用户详细信息
   - 在配置文件中启用账号后，脚本会尝试自动登录
   - 建议使用Selenium版本并先手动登录

## 输出结果

脚本会生成JSON文件：
- `fans_result.json` (基础版本)
- `fans_result_selenium.json` (Selenium版本)

结果格式示例：
```json
{
  "username": "雷军",
  "timestamp": "2024-01-01 12:00:00",
  "platforms": {
    "weibo": {
      "platform": "微博",
      "username": "雷军",
      "fans_count": 25000000,
      "formatted": "2500.00万",
      "url": "https://weibo.com/leijun"
    }
  }
}
```

## 常见问题

1. **ChromeDriver版本不匹配**
   - 确保ChromeDriver版本与Chrome浏览器版本匹配
   - 可以使用 `chromedriver --version` 和 `chrome://version` 检查版本

2. **网络连接问题**
   - 检查网络连接
   - 某些平台可能需要科学上网

3. **反爬虫限制**
   - 添加适当的延迟
   - 使用代理IP
   - 模拟真实用户行为

## 法律声明

本脚本仅供学习和研究使用。使用爬虫时请遵守：
- 目标网站的robots.txt协议
- 相关法律法规
- 不要过度频繁请求，避免对服务器造成压力
