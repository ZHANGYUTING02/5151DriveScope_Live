package com.drivescope.service;
import com.drivescope.domain.*;
import com.drivescope.dto.AuthDtos.*;
import com.drivescope.repository.*;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service @RequiredArgsConstructor
public class AuthService {
    private final UserRepository users; private final AuthSessionRepository sessions; private final PasswordEncoder encoder;
    @Transactional public LoginResponse login(LoginRequest request) {
        AppUser user = users.findByUsername(request.username()).filter(AppUser::isEnabled).orElseThrow(() -> new BadCredentialsException("Invalid username or password"));
        if (!encoder.matches(request.password(), user.getPasswordHash())) throw new BadCredentialsException("Invalid username or password");
        AuthSession session = sessions.save(new AuthSession(user));
        return new LoginResponse(session.getToken(), view(user));
    }
    public static UserView view(AppUser u) { return new UserView(u.getId(), u.getUsername(), u.getDisplayName(), u.getRole(), u.getOrganization()); }
}
