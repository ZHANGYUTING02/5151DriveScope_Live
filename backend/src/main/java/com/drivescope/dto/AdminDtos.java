package com.drivescope.dto;
import com.drivescope.domain.UserRole;
import jakarta.validation.constraints.NotBlank;
public final class AdminDtos {
    private AdminDtos() {}
    public record CreateUserRequest(@NotBlank String username, @NotBlank String password, @NotBlank String displayName, UserRole role, String organization) {}
}
