package com.drivescope.repository;

import com.drivescope.domain.Vehicle;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface VehicleRepository extends JpaRepository<Vehicle, UUID> {
    List<Vehicle> findByOwnerIdOrderByCreatedAtDesc(UUID ownerId);
    List<Vehicle> findByManufacturerOrganizationOrderByCreatedAtDesc(String organization);
    Optional<Vehicle> findByVehicleCode(String vehicleCode);
    long countByVehicleModelId(UUID vehicleModelId);
    long countDistinctOwnerByVehicleModelIdAndOwnerIsNotNull(UUID vehicleModelId);
}
