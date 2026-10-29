package com.drivescope.repository;
import com.drivescope.domain.AnalysisJob;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
import java.util.UUID;
public interface AnalysisJobRepository extends JpaRepository<AnalysisJob, UUID> {
    List<AnalysisJob> findByRequestedByIdOrderByCreatedAtDesc(UUID userId);
    List<AnalysisJob> findByAssetVehicleManufacturerOrganizationOrderByCreatedAtDesc(String organization);
}
