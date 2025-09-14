package com.jd.genie.auth.controller;

import com.jd.genie.auth.dto.AuthResponse;
import com.jd.genie.auth.dto.LoginRequest;
import com.jd.genie.auth.dto.RegisterRequest;
import com.jd.genie.auth.service.AuthService;
import jakarta.validation.Valid;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/auth")
@CrossOrigin(origins = "*")
@Slf4j
public class AuthController {
    
    @Autowired
    private AuthService authService;
    
    @PostMapping("/register")
    public ResponseEntity<?> register(@Valid @RequestBody RegisterRequest request) {
        try {
            AuthResponse response = authService.register(request);
            return ResponseEntity.ok(response);
        } catch (RuntimeException e) {
            log.error("注册失败: {}", e.getMessage());
            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }
    
    @PostMapping("/login")
    public ResponseEntity<?> login(@Valid @RequestBody LoginRequest request) {
        try {
            AuthResponse response = authService.login(request);
            return ResponseEntity.ok(response);
        } catch (RuntimeException e) {
            log.error("登录失败: {}", e.getMessage());
            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }
    
    @PostMapping("/logout")
    public ResponseEntity<?> logout() {
        // JWT是无状态的，前端删除token即可
        return ResponseEntity.ok(Map.of("message", "退出成功"));
    }
    
    @GetMapping("/me")
    public ResponseEntity<?> getCurrentUser() {
        // 获取当前用户信息，需要在Security配置中实现
        return ResponseEntity.ok(Map.of("message", "获取用户信息接口"));
    }
}