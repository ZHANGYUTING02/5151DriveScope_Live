package com.drivescope.controller;
import com.drivescope.domain.UserRole;
import com.drivescope.repository.AnalysisJobRepository;
import com.drivescope.security.CurrentUser;
import com.drivescope.service.StorageService;
import lombok.RequiredArgsConstructor;
import org.springframework.core.io.FileSystemResource;
import org.springframework.http.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.web.bind.annotation.*;
import java.util.UUID;

@RestController @RequestMapping("/api/files/jobs") @RequiredArgsConstructor
public class ResultFileController {
    private final com.drivescope.service.AssetAccessService access; private final AnalysisJobRepository jobs; private final StorageService storage;
    @GetMapping("/{id}") public ResponseEntity<FileSystemResource> result(@PathVariable UUID id) {
        var job=jobs.findById(id).orElseThrow();var user=CurrentUser.require();
        access.requireJob(user,job);
        if(job.getOutputRelativePath()==null)return ResponseEntity.notFound().build();
        return ResponseEntity.ok().contentType(MediaType.APPLICATION_JSON).body(new FileSystemResource(storage.resolve(job.getOutputRelativePath())));
    }
}
