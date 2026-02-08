package com.cmdi.springdeployment.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/")
public class HelloController {
    @GetMapping("hello")
    public String helloTest(){
        System.out.println("------- Hello World Here --------");
        return "------- Hello World Here --------";
    }
}
