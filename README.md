# 🌤️ 天气邮件服务

一个基于 Spring Boot 的天气邮件自动发送服务，每天早上 7:00 自动获取指定城市的天气预报并发送到指定邮箱。

## ✨ 功能特性

- 🌡️ **自动获取天气**：支持中国所有城市的天气预报查询
- 📧 **定时邮件发送**：每天早上 7:00 自动发送精美的 HTML 格式天气邮件
- 🎨 **精美邮件模板**：包含实时温度、湿度、空气质量、未来天气预报等详细信息
- 🔧 **灵活配置**：通过配置文件轻松设置城市、邮箱等信息
- 🚀 **RESTful API**：提供手动查询和触发发送的接口
- ⏰ **定时任务**：基于 Spring Scheduled 的可靠定时调度

## 🛠️ 技术栈

- **Java 8+**
- **Spring Boot 2.7.7**
- **Spring Mail** - 邮件发送
- **Spring Web** - RESTful API
- **Spring Scheduling** - 定时任务
- **Jackson** - JSON 解析
- **Maven** - 项目构建

## 📋 前置要求

- JDK 8 或更高版本
- Maven 3.6+
- 一个支持 SMTP 的邮箱账号（QQ邮箱、163邮箱、Gmail 等）

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/LeyiW/weather_report.git
cd weather_report
```

### 2. 配置应用

编辑 `src/main/resources/application.yml` 文件，配置以下信息：

#### 2.1 配置城市信息

```yaml
weather:
  city-code: "101010100"  # 城市编码（见下方城市编码表）
  city-name: "北京"        # 城市名称
```

**常用城市编码：**
- 北京: `101010100`
- 上海: `101020100`
- 广州: `101280101`
- 深圳: `101280601`
- 成都: `101270101`
- 杭州: `101210101`
- 武汉: `101200101`
- 南京: `101190101`
- 重庆: `101040100`
- 西安: `101110101`
- 长沙: `101250101`
- 郑州: `101180101`

更多城市编码请查询：[城市编码列表](https://github.com/baichengzhou/weather.api/blob/master/src/main/resources/citycode-2019-08-23.json)

#### 2.2 配置邮箱信息

**QQ邮箱配置示例：**
```yaml
spring:
  mail:
    host: smtp.qq.com
    port: 465
    username: your-email@qq.com
    password: your-authorization-code  # 邮箱授权码，不是登录密码！

mail:
  from: your-email@qq.com
  to: receiver-email@example.com
```

**163邮箱配置示例：**
```yaml
spring:
  mail:
    host: smtp.163.com
    port: 465
    username: your-email@163.com
    password: your-authorization-code

mail:
  from: your-email@163.com
  to: receiver-email@example.com
```

**Gmail配置示例：**
```yaml
spring:
  mail:
    host: smtp.gmail.com
    port: 587
    username: your-email@gmail.com
    password: your-app-password  # Gmail需要使用应用专用密码

mail:
  from: your-email@gmail.com
  to: receiver-email@example.com
```

#### 2.3 获取邮箱授权码

**QQ邮箱：**
1. 登录 QQ 邮箱
2. 点击"设置" → "账户"
3. 找到"POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV服务"
4. 开启"POP3/SMTP服务"或"IMAP/SMTP服务"
5. 点击"生成授权码"，按提示发送短信
6. 将生成的授权码填入 `password` 字段

**163邮箱：**
1. 登录 163 邮箱
2. 点击"设置" → "POP3/SMTP/IMAP"
3. 开启"POP3/SMTP服务"或"IMAP/SMTP服务"
4. 点击"生成授权码"，按提示发送短信
5. 将生成的授权码填入 `password` 字段

**Gmail：**
1. 登录 Google 账号
2. 进入"安全性"设置
3. 开启"两步验证"
4. 生成"应用专用密码"
5. 将应用专用密码填入 `password` 字段

### 3. 构建项目

```bash
mvn clean package
```

### 4. 运行应用

**方式一：使用 Maven**
```bash
mvn spring-boot:run
```

**方式二：使用 JAR 文件**
```bash
java -jar target/spring-deployment-0.0.1-SNAPSHOT.jar
```

**方式三：使用 Maven Wrapper（Windows）**
```bash
.\mvnw.cmd spring-boot:run
```

**方式四：使用 Maven Wrapper（Linux/Mac）**
```bash
./mvnw spring-boot:run
```

### 5. 验证运行

应用启动后，访问以下接口测试：

- 查看天气信息（纯文本）：http://localhost:8082/api/weather/info
- 查看天气信息（HTML）：http://localhost:8082/api/weather/html
- 手动触发发送邮件：http://localhost:8082/api/weather/send

## 📡 API 接口

### 1. 获取天气信息（纯文本）

**接口：** `GET /api/weather/info`

**说明：** 返回纯文本格式的天气信息

**示例：**
```bash
curl http://localhost:8082/api/weather/info
```

### 2. 获取天气信息（HTML）

**接口：** `GET /api/weather/html`

**说明：** 返回 HTML 格式的天气信息，可在浏览器中查看邮件预览效果

**示例：**
```bash
curl http://localhost:8082/api/weather/html
```

或在浏览器中访问：http://localhost:8082/api/weather/html

### 3. 手动触发发送邮件

**接口：** `GET /api/weather/send`

**说明：** 立即触发一次天气邮件发送（不等待定时任务）

**响应示例：**
```json
{
  "success": true,
  "message": "天气邮件发送成功！"
}
```

**示例：**
```bash
curl http://localhost:8082/api/weather/send
```

## ⏰ 定时任务

应用会在每天早上 **7:00** 自动执行以下操作：

1. 获取指定城市的天气预报
2. 生成精美的 HTML 格式邮件
3. 发送邮件到配置的收件人邮箱

**定时任务配置：**
- Cron 表达式：`0 0 7 * * ?`（每天早上 7:00）
- 如需修改时间，编辑 `WeatherEmailTask.java` 中的 `@Scheduled` 注解

**修改定时时间示例：**
```java
// 每天早上 8:30
@Scheduled(cron = "0 30 8 * * ?")

// 每天中午 12:00
@Scheduled(cron = "0 0 12 * * ?")

// 每天晚上 18:00
@Scheduled(cron = "0 0 18 * * ?")
```

## 📧 邮件内容

邮件包含以下信息：

- 🌡️ **实时温度**：当前温度
- 💧 **湿度信息**：相对湿度
- ⛅ **天气状况**：天气类型（晴、雨、多云等）
- 🌡️ **温度范围**：最低温度 ~ 最高温度
- 🌬️ **风向风力**：风向和风力等级
- 🌿 **空气质量**：AQI 指数、PM2.5、PM10
- 💡 **温馨提示**：天气相关的温馨提示
- 🤧 **感冒指数**：感冒指数提醒
- 📅 **未来天气预报**：未来 4 天的天气预报

## 🔧 配置说明

### 服务器端口

默认端口：`8082`

修改端口：编辑 `application.yml` 中的 `server.port`

```yaml
server:
  port: 8082  # 修改为你想要的端口
```

### 完整配置示例

```yaml
server:
  port: 8082

weather:
  city-code: "101010100"
  city-name: "北京"

spring:
  mail:
    host: smtp.qq.com
    port: 465
    username: your-email@qq.com
    password: your-authorization-code
    properties:
      mail:
        smtp:
          auth: true
          ssl:
            enable: true
          starttls:
            enable: true
            required: true

mail:
  from: your-email@qq.com
  to: receiver-email@example.com
```

## 🐳 Docker 部署

项目包含 Dockerfile，可以使用 Docker 部署：

### 构建镜像

```bash
docker build -t weather-report:latest .
```

### 运行容器

```bash
docker run -d \
  -p 8082:8082 \
  -v /path/to/application.yml:/app/config/application.yml \
  --name weather-report \
  weather-report:latest
```

## ❓ 常见问题

### 1. 邮件发送失败

**可能原因：**
- 邮箱授权码错误
- SMTP 服务器地址或端口配置错误
- 未开启邮箱的 SMTP 服务
- 网络连接问题

**解决方法：**
- 检查邮箱授权码是否正确（不是登录密码）
- 确认 SMTP 服务器地址和端口
- 确保已开启邮箱的 SMTP 服务
- 检查防火墙和网络设置

### 2. 天气数据获取失败

**可能原因：**
- 城市编码错误
- 网络连接问题
- 天气 API 服务异常

**解决方法：**
- 检查城市编码是否正确
- 确认网络连接正常
- 稍后重试或检查天气 API 服务状态

### 3. 定时任务不执行

**可能原因：**
- 应用未正常启动
- 系统时区设置不正确
- Cron 表达式配置错误

**解决方法：**
- 检查应用日志确认启动成功
- 确认系统时区设置正确
- 检查 `@Scheduled` 注解中的 Cron 表达式

### 4. 端口被占用

**解决方法：**
- 修改 `application.yml` 中的 `server.port`
- 或关闭占用端口的程序

## 📝 注意事项

1. **邮箱授权码安全**：请妥善保管邮箱授权码，不要泄露给他人
2. **配置文件安全**：不要将包含真实邮箱和密码的配置文件提交到 Git 仓库
3. **定时任务时区**：定时任务使用服务器系统时区，请确保时区设置正确
4. **网络要求**：应用需要能够访问互联网以获取天气数据
5. **邮箱限制**：部分邮箱服务商对 SMTP 发送频率有限制，请注意不要频繁发送

## 📄 许可证

本项目采用 MIT 许可证。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📮 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue：[GitHub Issues](https://github.com/LeyiW/weather_report/issues)
- 邮箱：leyiwangn123@gmail.com

---

**祝使用愉快！** ☀️📧
