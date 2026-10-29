package com.drivescope.domain;
import jakarta.persistence.*;
import lombok.*;
import java.time.Instant;
import java.util.UUID;
@Entity @Getter @Setter @NoArgsConstructor
public class Organization {
 @Id private UUID id = UUID.randomUUID();
 @Column(nullable=false,unique=true) private String name; private int retentionDays = 30; private boolean autoPublishLowRisk = false; private String analysisModelKey = "yolo-llm";
 private Instant createdAt = Instant.now();
}
