# 配置文件使用指南

## 快速开始

1. **编辑配置文件**
   
   打开 `config.json` 文件，填写你的账号信息：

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
      "phone": "你的手机号",
      "verification_code": "",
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

2. **配置说明**

   - **微博/抖音**: 
     - **username**: 你的账号用户名
     - **password**: 你的账号密码
   - **小红书**:
     - **phone**: 你的手机号
     - **password**: 你的密码
   - **enabled**: 设置为 `true` 才会使用该账号登录，`false` 则跳过登录

3. **设置参数**

   - **request_delay**: 请求之间的延迟时间（秒），避免请求过快
   - **timeout**: 请求超时时间（秒）
   - **headless**: Selenium版本是否使用无头模式（仅Selenium版本有效）

## 安全提示

⚠️ **重要：配置文件包含敏感信息**

- `config.json` 已添加到 `.gitignore`，不会被提交到 Git
- 不要将 `config.json` 分享给他人
- 如果使用 Git，确保 `config.json` 不会被提交

## 使用示例

### 使用默认配置

```bash
python fans_scraper.py
```

### 指定配置文件

```bash
python fans_scraper.py -c config.json
```

### 指定要抓取的用户

```bash
python fans_scraper.py -u 雷军
```

### 同时指定配置和用户

```bash
python fans_scraper.py -c config.json -u 雷军
```

## 注意事项

1. **账号安全**
   - 建议使用专门的测试账号，不要使用主账号
   - 某些平台可能需要手机验证码，脚本可能无法自动处理

2. **登录功能**
   - 当前版本的登录功能是框架性的，实际登录逻辑需要根据各平台的API实现
   - 对于复杂的登录流程（如验证码），可能需要手动登录后使用cookie

3. **平台限制**
   - 微博：可能需要处理验证码
   - 抖音：需要处理加密参数，建议使用官方API
   - 小红书：使用手机号+密码登录，在配置文件中填写手机号和密码即可

4. **小红书登录流程**
   - 在配置文件中填写手机号和密码，并设置 `enabled: true`
   - 运行脚本时，会自动使用配置的账号密码登录
   - 登录成功后，可以获取用户粉丝数等信息

5. **测试小红书功能**
   ```bash
   # 运行专门的测试脚本
   python test_xiaohongshu.py
   ```
