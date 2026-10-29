package com.drivescope.domain;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;
import java.util.UUID;

@Entity
@Getter
@Setter
@NoArgsConstructor
public class Vehicle {
    @Id private UUID id = UUID.randomUUID();
    @Column(nullable = false, unique = true) private String vehicleCode;
    @Column(nullable = false) private String manufacturerOrganization;
    @Column(nullable = false) private String modelName;
    @Column(unique = true) private String vin;
    private String licensePlate;
    private String brand;
    private Integer modelYear;
    private String operationalStatus = "ACTIVE";
    @Column(length = 2000) private String notes;
    @ManyToOne private VehicleModel vehicleModel;
    @ManyToOne private AppUser owner;
    @Version private long version;
    private String bindingCodeHash;
    private Instant createdAt = Instant.now();
}
