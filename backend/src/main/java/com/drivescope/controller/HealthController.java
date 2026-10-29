package com.drivescope.controller;
import org.springframework.web.bind.annotation.*;
@RestController public class HealthController { @GetMapping("/api/health") public Object health(){return java.util.Map.of("status","ok","service","Spring Boot");} }
