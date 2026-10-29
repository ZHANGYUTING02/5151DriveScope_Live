package com.drivescope.config;
import org.springframework.context.annotation.*;
import org.springframework.scheduling.annotation.*;
import org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor;
import java.util.concurrent.Executor;
@Configuration @EnableAsync @EnableScheduling
public class AsyncConfig {
 @Bean(name="taskExecutor") public Executor taskExecutor(){ThreadPoolTaskExecutor e=new ThreadPoolTaskExecutor();e.setCorePoolSize(1);e.setMaxPoolSize(1);e.setQueueCapacity(16);e.setThreadNamePrefix("inference-");e.initialize();return e;}
}
