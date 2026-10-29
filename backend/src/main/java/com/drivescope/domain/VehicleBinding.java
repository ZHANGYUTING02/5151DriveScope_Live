package com.drivescope.domain;
import jakarta.persistence.*;
import lombok.*;
import java.time.Instant;
import java.util.UUID;
@Entity @Getter @Setter @NoArgsConstructor
public class VehicleBinding {
 @Id private UUID id = UUID.randomUUID();
 @ManyToOne(optional=false) private Vehicle vehicle; @ManyToOne(optional=false) private AppUser driver; private String organization; private Instant endedAt;
 private Instant createdAt = Instant.now();
}
