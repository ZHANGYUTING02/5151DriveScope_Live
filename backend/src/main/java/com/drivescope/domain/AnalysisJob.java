package com.drivescope.domain;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;
import java.util.UUID;

@Entity @Getter @Setter @NoArgsConstructor
public class AnalysisJob {
    @Id private UUID id = UUID.randomUUID();
    @ManyToOne(optional = false) private AppUser requestedBy;
    @ManyToOne(optional = false) private MediaAsset asset;
    @Enumerated(EnumType.STRING) private JobStatus status = JobStatus.QUEUED;
    private String modelKey;
    @Column(length = 1000000) private String resultJson;
    private String outputRelativePath;
    private String errorMessage;
    private String requestId;
    private String modelVersion;
    private int attempts;
    private Instant startedAt;
    private Instant createdAt = Instant.now();
    private Instant completedAt;
}
