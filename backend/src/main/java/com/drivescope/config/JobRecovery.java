package com.drivescope.config;
import com.drivescope.repository.AnalysisJobRepository;
import com.drivescope.domain.JobStatus;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;
import lombok.RequiredArgsConstructor;
import java.time.Instant;
@Component @RequiredArgsConstructor
public class JobRecovery implements CommandLineRunner {
 private final AnalysisJobRepository jobs;
 public void run(String...args){for(var j:jobs.findAll())if(j.getStatus()==JobStatus.QUEUED||j.getStatus()==JobStatus.PROCESSING){j.setStatus(JobStatus.FAILED);j.setCompletedAt(Instant.now());j.setErrorMessage("Service restart interrupted this job. Please submit it again.");jobs.save(j);}}
}
