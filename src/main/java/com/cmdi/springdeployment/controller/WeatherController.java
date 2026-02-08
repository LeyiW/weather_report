package com.cmdi.springdeployment.controller;

import com.cmdi.springdeployment.service.WeatherService;
import com.cmdi.springdeployment.task.WeatherEmailTask;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.HashMap;
import java.util.Map;

/**
 * 天气接口控制器 - 提供手动查看和触发功能
 */
@RestController
@RequestMapping("/api/weather")
public class WeatherController {

    private final WeatherService weatherService;
    private final WeatherEmailTask weatherEmailTask;

    public WeatherController(WeatherService weatherService, WeatherEmailTask weatherEmailTask) {
        this.weatherService = weatherService;
        this.weatherEmailTask = weatherEmailTask;
    }

    /**
     * 查看当前天气信息（纯文本）
     * GET /api/weather/info
     */
    @GetMapping("/info")
    public String getWeatherInfo() {
        return weatherService.getWeatherInfo();
    }

    /**
     * 查看当前天气信息（HTML格式）
     * GET /api/weather/html
     */
    @GetMapping(value = "/html", produces = "text/html;charset=UTF-8")
    public String getWeatherHtml() {
        return weatherService.getWeatherInfoHtml();
    }

    /**
     * 手动触发发送天气邮件
     * GET /api/weather/send
     */
    @GetMapping("/send")
    public Map<String, Object> sendWeatherEmail() {
        Map<String, Object> result = new HashMap<>();
        try {
            weatherEmailTask.sendWeatherEmailNow();
            result.put("success", true);
            result.put("message", "天气邮件发送成功！");
        } catch (Exception e) {
            result.put("success", false);
            result.put("message", "天气邮件发送失败: " + e.getMessage());
        }
        return result;
    }
}
