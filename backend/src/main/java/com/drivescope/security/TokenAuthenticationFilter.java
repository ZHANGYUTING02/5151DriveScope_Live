package com.drivescope.security;
import com.drivescope.repository.AuthSessionRepository;
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import java.io.IOException;
import java.time.Instant;
import java.util.List;

@Component @RequiredArgsConstructor
public class TokenAuthenticationFilter extends OncePerRequestFilter {
    private final AuthSessionRepository sessions;
    @Override protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain) throws ServletException, IOException {
        String value = req.getHeader("Authorization");
        if (value != null && value.startsWith("Bearer ")) sessions.findByToken(value.substring(7)).filter(s -> s.getExpiresAt().isAfter(Instant.now()) && s.getUser().isEnabled()).ifPresent(s -> {
            var auth = new UsernamePasswordAuthenticationToken(s.getUser(), null, List.of(new SimpleGrantedAuthority("ROLE_" + s.getUser().getRole().name())));
            SecurityContextHolder.getContext().setAuthentication(auth);
        });
        chain.doFilter(req, res);
    }
}
