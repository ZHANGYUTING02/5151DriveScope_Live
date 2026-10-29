package com.drivescope.controller;
import com.drivescope.domain.UserRole;
import com.drivescope.security.CurrentUser;
import org.springframework.web.bind.annotation.*;
import java.util.*;

@RestController @RequestMapping("/api/workspace")
public class WorkspaceController {
    @GetMapping public Object workspace() {
        var u=CurrentUser.require(); Map<UserRole,List<String>> modules=Map.of(
            UserRole.ADMIN,List.of("Users and Roles","All Images and Videos","All Analysis Jobs","Role Workspaces"),
            UserRole.DRIVER,List.of("Realtime Analysis"),
            UserRole.ENTERPRISE_ADMIN,List.of("Vehicles and Users","Vehicle Images and Videos","Vehicle Analysis Records"),
            UserRole.RESEARCHER,List.of("Experiment Lab","nuScenes and Test Data","Model Analysis Jobs"),
            UserRole.REVIEWER,List.of("Review Queue and Decisions","Analysis Evidence Records")
        ); return Map.of("role",u.getRole(),"modules",modules.get(u.getRole()),"organization",Objects.requireNonNullElse(u.getOrganization(),"Personal Workspace"));
    }
}
