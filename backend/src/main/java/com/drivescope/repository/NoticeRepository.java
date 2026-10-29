package com.drivescope.repository;
import com.drivescope.domain.Notice;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.UUID;
public interface NoticeRepository extends JpaRepository<Notice, UUID> {}
