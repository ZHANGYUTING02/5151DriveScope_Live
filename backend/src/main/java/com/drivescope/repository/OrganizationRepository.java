package com.drivescope.repository;
import com.drivescope.domain.Organization;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.UUID;
public interface OrganizationRepository extends JpaRepository<Organization, UUID> {}
