package com.drivescope.security;
import com.drivescope.domain.AppUser;
public final class CurrentUser {
    private CurrentUser() {}
    public static AppUser require() {
        var auth = org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
        if (auth == null || !(auth.getPrincipal() instanceof AppUser user)) throw new org.springframework.security.access.AccessDeniedException("Not authenticated");
        return user;
    }
}
