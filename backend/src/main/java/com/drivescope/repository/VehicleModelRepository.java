package com.drivescope.repository;

import com.drivescope.domain.VehicleModel;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface VehicleModelRepository extends JpaRepository<VehicleModel, UUID> {
    List<VehicleModel> findByOrganizationOrderByBrandAscModelNameAsc(String organization);
    Optional<VehicleModel> findByOrganizationAndModelCode(String organization, String modelCode);
}
