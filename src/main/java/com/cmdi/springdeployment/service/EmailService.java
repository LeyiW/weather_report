package com.cmdi.springdeployment.service;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.stereotype.Service;

import javax.mail.MessagingException;
import javax.mail.internet.MimeMessage;

/**
 * 邮件发送服务
 */
@Service
public class EmailService {

    private static final Logger log = LoggerFactory.getLogger(EmailService.class);

    private final JavaMailSender mailSender;

    @Value("${mail.from}")
    private String fromEmail;

    @Value("${mail.to}")
    private String toEmail;

    public EmailService(JavaMailSender mailSender) {
        this.mailSender = mailSender;
    }

    /**
     * 发送HTML格式邮件
     *
     * @param subject 邮件主题
     * @param htmlContent HTML邮件内容
     */
    public void sendHtmlEmail(String subject, String htmlContent) {
        try {
            MimeMessage message = mailSender.createMimeMessage();
            MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");

            helper.setFrom(fromEmail);
            helper.setTo(toEmail);
            helper.setSubject(subject);
            helper.setText(htmlContent, true);

            mailSender.send(message);
            log.info("天气邮件发送成功！收件人: {}", toEmail);
        } catch (MessagingException e) {
            log.error("邮件发送失败！收件人: {}，错误: {}", toEmail, e.getMessage(), e);
        }
    }

    /**
     * 发送纯文本邮件
     *
     * @param subject 邮件主题
     * @param textContent 邮件文本内容
     */
    public void sendTextEmail(String subject, String textContent) {
        try {
            MimeMessage message = mailSender.createMimeMessage();
            MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");

            helper.setFrom(fromEmail);
            helper.setTo(toEmail);
            helper.setSubject(subject);
            helper.setText(textContent, false);

            mailSender.send(message);
            log.info("天气邮件发送成功！收件人: {}", toEmail);
        } catch (MessagingException e) {
            log.error("邮件发送失败！收件人: {}，错误: {}", toEmail, e.getMessage(), e);
        }
    }
}
