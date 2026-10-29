package com.drivescope.domain;
import jakarta.persistence.*;
import lombok.*;
import java.time.Instant;
import java.util.UUID;
@Entity @Getter @Setter @NoArgsConstructor
public class Notice {
 @Version private long lockVersion;
 @Id private UUID id = UUID.randomUUID();
 @ManyToOne(optional=false) private ReviewCase reviewCase; private String organization; @Column(length=2000) private String content; private String scope = "VEHICLE"; private String risk = "LOW"; private String status = "DRAFT"; private int revision = 1; private Integer approvedRevision; private UUID draftedBy; private UUID approvedBy; private String approvalReason; private Instant publishedAt;
 private Instant createdAt = Instant.now();
}
