package com.drivescope.domain;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;
import java.util.UUID;

@Entity
@Getter @Setter @NoArgsConstructor
@Table(name = "vehicle_models", uniqueConstraints = @UniqueConstraint(columnNames = {"organization", "modelCode"}))
public class VehicleModel {
    @Id private UUID id = UUID.randomUUID();
    @Column(nullable = false) private String organization;
    @Column(nullable = false) private String modelCode;
    @Column(nullable = false) private String brand;
    @Column(nullable = false) private String modelName;
    private Integer modelYear;
    private String bodyStyle;
    private String powertrain;
    private Integer seats;
    private String analysisModelKey = "organization-default";
    @Column(length = 2000) private String notes;
    private Instant createdAt = Instant.now();
}
