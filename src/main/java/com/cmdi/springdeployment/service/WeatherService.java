package com.cmdi.springdeployment.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

/**
 * 天气服务 - 从免费天气API获取天气数据
 */
@Service
public class WeatherService {

    private static final Logger log = LoggerFactory.getLogger(WeatherService.class);

    private static final String WEATHER_API_URL = "http://t.weather.itboy.net/api/weather/city/";

    @Value("${weather.city-code}")
    private String cityCode;

    @Value("${weather.city-name}")
    private String cityName;

    private final RestTemplate restTemplate;
    private final ObjectMapper objectMapper;

    public WeatherService() {
        this.restTemplate = new RestTemplate();
        this.objectMapper = new ObjectMapper();
    }

    /**
     * 获取天气信息，返回格式化的天气描述字符串
     */
    public String getWeatherInfo() {
        try {
            String url = WEATHER_API_URL + cityCode;
            log.info("正在获取天气数据，城市: {}，编码: {}", cityName, cityCode);

            String response = restTemplate.getForObject(url, String.class);
            JsonNode root = objectMapper.readTree(response);

            // 检查API返回状态
            int status = root.path("status").asInt();
            if (status != 200) {
                String message = root.path("message").asText("未知错误");
                log.error("天气API返回错误: {}", message);
                return "天气数据获取失败: " + message;
            }

            JsonNode data = root.path("data");
            JsonNode forecast = data.path("forecast");

            // 获取今天的天气预报（forecast数组第一个元素是今天）
            JsonNode today = forecast.get(0);

            String city = root.path("cityInfo").path("city").asText(cityName);
            String updateTime = root.path("cityInfo").path("updateTime").asText("");
            String todayDate = today.path("ymd").asText("");
            String weatherType = today.path("type").asText("未知");
            String highTemp = today.path("high").asText("");
            String lowTemp = today.path("low").asText("");
            String windDirection = today.path("fx").asText("");
            String windLevel = today.path("fl").asText("");
            String aqi = today.path("aqi").asInt(0) + "";
            String notice = today.path("notice").asText("");

            // 获取当前实时温度
            String currentTemp = data.path("wendu").asText("N/A");
            String humidity = data.path("shidu").asText("N/A");
            String pm25 = data.path("pm25").asText("N/A");
            String pm10 = data.path("pm10").asText("N/A");
            String quality = data.path("quality").asText("N/A");
            String ganmao = data.path("ganmao").asText("");

            StringBuilder sb = new StringBuilder();
            sb.append("🌤 ").append(city).append(" 天气预报\n");
            sb.append("━━━━━━━━━━━━━━━━━━━━━━━━\n\n");
            sb.append("📅 日期: ").append(todayDate).append("\n");
            sb.append("🕐 更新时间: ").append(updateTime).append("\n\n");

            sb.append("【实时数据】\n");
            sb.append("🌡 当前温度: ").append(currentTemp).append("℃\n");
            sb.append("💧 相对湿度: ").append(humidity).append("\n");
            sb.append("🏭 PM2.5: ").append(pm25).append("\n");
            sb.append("🏭 PM10: ").append(pm10).append("\n");
            sb.append("🌿 空气质量: ").append(quality).append("\n\n");

            sb.append("【今日预报】\n");
            sb.append("⛅ 天气: ").append(weatherType).append("\n");
            sb.append("🌡 温度: ").append(lowTemp).append(" ~ ").append(highTemp).append("\n");
            sb.append("🌬 风向: ").append(windDirection).append(" ").append(windLevel).append("\n");
            sb.append("📊 空气质量指数: ").append(aqi).append("\n\n");

            sb.append("💡 温馨提示: ").append(notice).append("\n");
            sb.append("🤧 感冒指数: ").append(ganmao).append("\n\n");

            // 添加未来几天的天气预报
            sb.append("【未来天气预报】\n");
            sb.append("━━━━━━━━━━━━━━━━━━━━━━━━\n");
            int count = Math.min(forecast.size(), 5);
            for (int i = 1; i < count; i++) {
                JsonNode day = forecast.get(i);
                sb.append("📅 ").append(day.path("ymd").asText(""))
                  .append(" (").append(day.path("week").asText("")).append(")")
                  .append(": ").append(day.path("type").asText(""))
                  .append("  ").append(day.path("low").asText(""))
                  .append(" ~ ").append(day.path("high").asText(""))
                  .append("  ").append(day.path("fx").asText(""))
                  .append(" ").append(day.path("fl").asText(""))
                  .append("\n");
            }

            log.info("成功获取 {} 天气数据", city);
            return sb.toString();

        } catch (Exception e) {
            log.error("获取天气数据异常", e);
            return "天气数据获取失败: " + e.getMessage();
        }
    }

    /**
     * 获取天气信息的HTML格式（用于邮件正文）
     */
    public String getWeatherInfoHtml() {
        try {
            String url = WEATHER_API_URL + cityCode;
            log.info("正在获取天气数据(HTML)，城市: {}，编码: {}", cityName, cityCode);

            String response = restTemplate.getForObject(url, String.class);
            JsonNode root = objectMapper.readTree(response);

            int status = root.path("status").asInt();
            if (status != 200) {
                return "<p style='color:red;'>天气数据获取失败</p>";
            }

            JsonNode data = root.path("data");
            JsonNode forecast = data.path("forecast");
            JsonNode today = forecast.get(0);

            String city = root.path("cityInfo").path("city").asText(cityName);
            String updateTime = root.path("cityInfo").path("updateTime").asText("");
            String todayDate = today.path("ymd").asText("");
            String weatherType = today.path("type").asText("未知");
            String highTemp = today.path("high").asText("");
            String lowTemp = today.path("low").asText("");
            String windDirection = today.path("fx").asText("");
            String windLevel = today.path("fl").asText("");
            String aqi = today.path("aqi").asInt(0) + "";
            String notice = today.path("notice").asText("");
            String currentTemp = data.path("wendu").asText("N/A");
            String humidity = data.path("shidu").asText("N/A");
            String pm25 = data.path("pm25").asText("N/A");
            String pm10 = data.path("pm10").asText("N/A");
            String quality = data.path("quality").asText("N/A");
            String ganmao = data.path("ganmao").asText("");

            StringBuilder html = new StringBuilder();
            html.append("<!DOCTYPE html><html><head><meta charset='UTF-8'></head><body>");
            html.append("<div style='max-width:600px;margin:0 auto;font-family:Arial,sans-serif;'>");

            // 标题
            html.append("<div style='background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);");
            html.append("color:white;padding:30px;border-radius:10px 10px 0 0;text-align:center;'>");
            html.append("<h1 style='margin:0;font-size:28px;'>☀️ ").append(city).append(" 天气预报</h1>");
            html.append("<p style='margin:10px 0 0;opacity:0.9;'>").append(todayDate).append(" | 更新于 ").append(updateTime).append("</p>");
            html.append("</div>");

            // 实时温度
            html.append("<div style='background:#f8f9fa;padding:25px;text-align:center;'>");
            html.append("<div style='font-size:60px;font-weight:bold;color:#333;'>").append(currentTemp).append("°C</div>");
            html.append("<div style='font-size:20px;color:#666;margin-top:5px;'>").append(weatherType).append("</div>");
            html.append("<div style='font-size:14px;color:#999;margin-top:5px;'>").append(lowTemp).append(" ~ ").append(highTemp).append("</div>");
            html.append("</div>");

            // 详细信息
            html.append("<div style='padding:20px;background:white;'>");
            html.append("<table style='width:100%;border-collapse:collapse;'>");
            html.append("<tr>");
            html.append("<td style='padding:12px;border-bottom:1px solid #eee;color:#666;'>💧 湿度</td>");
            html.append("<td style='padding:12px;border-bottom:1px solid #eee;text-align:right;font-weight:bold;'>").append(humidity).append("</td>");
            html.append("</tr><tr>");
            html.append("<td style='padding:12px;border-bottom:1px solid #eee;color:#666;'>🌬 风向</td>");
            html.append("<td style='padding:12px;border-bottom:1px solid #eee;text-align:right;font-weight:bold;'>").append(windDirection).append(" ").append(windLevel).append("</td>");
            html.append("</tr><tr>");
            html.append("<td style='padding:12px;border-bottom:1px solid #eee;color:#666;'>🌿 空气质量</td>");
            html.append("<td style='padding:12px;border-bottom:1px solid #eee;text-align:right;font-weight:bold;'>").append(quality).append(" (AQI:").append(aqi).append(")</td>");
            html.append("</tr><tr>");
            html.append("<td style='padding:12px;border-bottom:1px solid #eee;color:#666;'>🏭 PM2.5 / PM10</td>");
            html.append("<td style='padding:12px;border-bottom:1px solid #eee;text-align:right;font-weight:bold;'>").append(pm25).append(" / ").append(pm10).append("</td>");
            html.append("</tr>");
            html.append("</table>");
            html.append("</div>");

            // 温馨提示
            html.append("<div style='padding:15px 20px;background:#fff3cd;border-left:4px solid #ffc107;margin:10px 20px;border-radius:4px;'>");
            html.append("<strong>💡 温馨提示：</strong>").append(notice);
            html.append("</div>");
            html.append("<div style='padding:15px 20px;background:#d4edda;border-left:4px solid #28a745;margin:10px 20px;border-radius:4px;'>");
            html.append("<strong>🤧 感冒指数：</strong>").append(ganmao);
            html.append("</div>");

            // 未来天气
            html.append("<div style='padding:20px;background:white;'>");
            html.append("<h3 style='color:#333;border-bottom:2px solid #667eea;padding-bottom:10px;'>📅 未来天气</h3>");
            html.append("<table style='width:100%;border-collapse:collapse;'>");
            html.append("<tr style='background:#f8f9fa;'>");
            html.append("<th style='padding:10px;text-align:left;'>日期</th>");
            html.append("<th style='padding:10px;text-align:center;'>天气</th>");
            html.append("<th style='padding:10px;text-align:center;'>温度</th>");
            html.append("<th style='padding:10px;text-align:right;'>风力</th>");
            html.append("</tr>");

            int count = Math.min(forecast.size(), 5);
            for (int i = 1; i < count; i++) {
                JsonNode day = forecast.get(i);
                String bgColor = (i % 2 == 0) ? "#f8f9fa" : "white";
                html.append("<tr style='background:").append(bgColor).append(";'>");
                html.append("<td style='padding:10px;'>").append(day.path("ymd").asText("")).append("<br><small style='color:#999;'>").append(day.path("week").asText("")).append("</small></td>");
                html.append("<td style='padding:10px;text-align:center;'>").append(day.path("type").asText("")).append("</td>");
                html.append("<td style='padding:10px;text-align:center;'>").append(day.path("low").asText("")).append(" ~ ").append(day.path("high").asText("")).append("</td>");
                html.append("<td style='padding:10px;text-align:right;'>").append(day.path("fx").asText("")).append(" ").append(day.path("fl").asText("")).append("</td>");
                html.append("</tr>");
            }
            html.append("</table>");
            html.append("</div>");

            // 页脚
            html.append("<div style='background:#f8f9fa;padding:15px;text-align:center;border-radius:0 0 10px 10px;'>");
            html.append("<p style='margin:0;color:#999;font-size:12px;'>此邮件由天气预报服务自动发送 | 每日早上 7:00</p>");
            html.append("</div>");

            html.append("</div></body></html>");

            log.info("成功生成 {} HTML天气报告", city);
            return html.toString();

        } catch (Exception e) {
            log.error("生成HTML天气报告异常", e);
            return "<p style='color:red;'>天气数据获取失败: " + e.getMessage() + "</p>";
        }
    }

    public String getCityName() {
        return cityName;
    }
}
