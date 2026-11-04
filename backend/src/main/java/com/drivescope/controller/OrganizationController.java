package com.drivescope.controller;
import com.drivescope.domain.*;
import com.drivescope.dto.AuthDtos.UserView;
import com.drivescope.repository.*;
import com.drivescope.security.CurrentUser;
import com.drivescope.service.*;
import lombok.RequiredArgsConstructor;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;
import org.springframework.transaction.annotation.Transactional;
import java.util.*;
@RestController @RequestMapping("/api/organization") @RequiredArgsConstructor
public class OrganizationController {
 private final UserRepository users;private final OrganizationRepository organizations;private final AuditEventRepository events;private final BusinessAccess access;private final AuditService audit;private final PasswordEncoder encoder;
 public record Member(@NotBlank @Size(max=100) String username,@NotBlank @Size(min=8,max=100) String password,@NotBlank String displayName,@NotNull UserRole role){}
 public record PasswordReset(@NotBlank @Size(min=8,max=100) String password){}
 public record Policy(@Min(1) @Max(3650) int retentionDays,boolean autoPublishLowRisk,@NotBlank String analysisModelKey){}
 @GetMapping public Object info(){AppUser u=CurrentUser.require();return Map.of("name",Objects.requireNonNullElse(u.getOrganization(),"Personal Workspace"),"hierarchy",List.of("ENTERPRISE_ADMIN","RESEARCHER","REVIEWER"));}
 @GetMapping("/members") public List<UserView> members(){AppUser u=access.role(UserRole.ENTERPRISE_ADMIN,UserRole.ADMIN);return users.findAll().stream().filter(m->u.getRole()==UserRole.ADMIN||access.inOrganization(u,m.getOrganization())).map(AuthService::view).toList();}
 @PostMapping("/members") @Transactional public UserView member(@Valid @RequestBody Member r){AppUser u=access.role(UserRole.ENTERPRISE_ADMIN);if(!Set.of(UserRole.RESEARCHER,UserRole.REVIEWER,UserRole.ENTERPRISE_ADMIN).contains(r.role()))throw new IllegalArgumentException("Only staff roles in this organization can be created");if(users.findByUsername(r.username()).isPresent())throw new IllegalArgumentException("Username already exists");AppUser m=new AppUser();m.setUsername(r.username());m.setDisplayName(r.displayName());m.setPasswordHash(encoder.encode(r.password()));m.setRole(r.role());m.setOrganization(u.getOrganization());m.setEnterprise(u.getEnterprise());users.save(m);audit.record(u,u.getOrganization(),"MEMBER_CREATE",m.getId(),r.role().name());return AuthService.view(m);}
 @PutMapping("/members/{id}/password") @Transactional public Object resetPassword(@PathVariable UUID id,@Valid @RequestBody PasswordReset r){AppUser u=access.role(UserRole.ENTERPRISE_ADMIN);AppUser m=users.findById(id).orElseThrow();if(m.getEnterprise()==null||u.getEnterprise()==null||!m.getEnterprise().getId().equals(u.getEnterprise().getId()))throw new org.springframework.security.access.AccessDeniedException("Member is outside your organization");if(m.getRole()==UserRole.ADMIN)throw new org.springframework.security.access.AccessDeniedException("Platform admin password cannot be reset here");m.setPasswordHash(encoder.encode(r.password()));users.save(m);audit.record(u,u.getOrganization(),"MEMBER_PASSWORD_RESET",m.getId(),"role="+m.getRole().name());return AuthService.view(m);}
 @GetMapping("/policy") public Organization policy(){AppUser u=access.role(UserRole.ENTERPRISE_ADMIN);return organizations.findById(u.getEnterprise().getId()).orElseThrow();}
 @PutMapping("/policy") @Transactional public Organization policy(@Valid @RequestBody Policy r){AppUser u=access.role(UserRole.ENTERPRISE_ADMIN);if(!Set.of("yolov8n","yolo-llm").contains(r.analysisModelKey()))throw new IllegalArgumentException("Unsupported organization model");Organization o=organizations.findById(u.getEnterprise().getId()).orElseThrow();o.setRetentionDays(r.retentionDays());o.setAutoPublishLowRisk(r.autoPublishLowRisk());o.setAnalysisModelKey(r.analysisModelKey());organizations.save(o);audit.record(u,u.getOrganization(),"POLICY_CHANGE",o.getId(),"retentionDays="+r.retentionDays()+", model="+r.analysisModelKey());return o;}
 @GetMapping("/audit") public List<AuditEvent> audit(){AppUser u=access.role(UserRole.ADMIN,UserRole.ENTERPRISE_ADMIN);return events.findAll().stream().filter(e->u.getRole()==UserRole.ADMIN||access.inOrganization(u,e.getOrganization())).sorted(Comparator.comparing(AuditEvent::getCreatedAt).reversed()).limit(500).toList();}
}
