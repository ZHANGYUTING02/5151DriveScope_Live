package com.drivescope.controller;
import com.drivescope.dto.AuthDtos.*;
import com.drivescope.security.CurrentUser;
import com.drivescope.service.AuthService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

@RestController @RequestMapping("/api/auth") @RequiredArgsConstructor
public class AuthController {
    private final AuthService auth;
    private final com.drivescope.repository.AuthSessionRepository sessions;
    @PostMapping("/logout") public Object logout(@RequestHeader("Authorization") String authorization){if(authorization.startsWith("Bearer "))sessions.deleteById(authorization.substring(7));return java.util.Map.of("ok",true);}
    @PostMapping("/login") public LoginResponse login(@Valid @RequestBody LoginRequest request) { return auth.login(request); }
    @GetMapping("/me") public UserView me() { return AuthService.view(CurrentUser.require()); }
}
