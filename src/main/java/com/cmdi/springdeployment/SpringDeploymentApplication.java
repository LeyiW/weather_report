package com.cmdi.springdeployment;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
public class SpringDeploymentApplication {

	public static void main(String[] args) {
		SpringApplication.run(SpringDeploymentApplication.class, args);
	}

}
