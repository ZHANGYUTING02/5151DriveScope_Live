package com.drivescope.repository;
import com.drivescope.domain.VehicleBinding;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.UUID;
public interface VehicleBindingRepository extends JpaRepository<VehicleBinding, UUID> {}
