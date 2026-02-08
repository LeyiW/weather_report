package com.cmdi.springdeployment.task;

import com.cmdi.springdeployment.service.EmailService;
import com.cmdi.springdeployment.service.WeatherService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/**
 * 天气邮件定时任务
 * 每天早上7:00自动发送天气预报邮件
 */
@Component
public class WeatherEmailTask {

    private static final Logger log = LoggerFactory.getLogger(WeatherEmailTask.class);

    private final WeatherService weatherService;
    private final EmailService emailService;

    public WeatherEmailTask(WeatherService weatherService, EmailService emailService) {
        this.weatherService = weatherService;
        this.emailService = emailService;
    }

    /**
     * 每天早上7:00执行（cron: 秒 分 时 日 月 星期）
     */
    @Scheduled(cron = "0 0 7 * * ?")
    public void sendDailyWeatherEmail() {
        log.info("========== 开始执行每日天气邮件任务 ==========");
        try {
            // 获取HTML格式的天气信息
            String weatherHtml = weatherService.getWeatherInfoHtml();
            String cityName = weatherService.getCityName();

            // 构建邮件主题
            String date = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd"));
            String subject = "☀️ " + cityName + "天气预报 - " + date;

            // 发送邮件
            emailService.sendHtmlEmail(subject, weatherHtml);

            log.info("========== 每日天气邮件任务执行完毕 ==========");
        } catch (Exception e) {
            log.error("每日天气邮件任务执行异常", e);
        }
    }

    /**
     * 手动触发发送天气邮件（可用于测试）
     */
    public void sendWeatherEmailNow() {
        log.info("手动触发天气邮件发送...");
        sendDailyWeatherEmail();
    }
}
