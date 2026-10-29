package com.drivescope.domain;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;
import java.util.UUID;

@Entity @Getter @Setter @NoArgsConstructor
public class AuthSession {
    @Id private String token;
    @ManyToOne(optional = false) private AppUser user;
    private Instant expiresAt;
    public AuthSession(AppUser user) { this.token = UUID.randomUUID().toString(); this.user = user; this.expiresAt = Instant.now().plusSeconds(28800); }
}
