package com.drivescope.service;
import com.drivescope.domain.*;
import com.drivescope.repository.*;
import lombok.RequiredArgsConstructor;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.slf4j.*;
import java.time.Instant;
import java.nio.file.Files;
@Component @RequiredArgsConstructor
public class TemporaryAssetCleaner {
 private final MediaAssetRepository assets;private final AnalysisJobRepository jobs;private final AuthSessionRepository sessions;private final StorageService storage;
 private static final Logger log=LoggerFactory.getLogger(TemporaryAssetCleaner.class);
 @Scheduled(fixedDelayString="PT1H") public void clean(){
  for(var asset:assets.findAll())if(asset.getScope()!=AssetScope.BUILTIN&&asset.getExpiresAt()!=null&&!asset.getExpiresAt().isAfter(Instant.now()))try{
   var linked=jobs.findAll().stream().filter(j->j.getAsset().getId().equals(asset.getId())).toList();
   if(linked.stream().anyMatch(j->j.getStatus()==JobStatus.PROCESSING||j.getStatus()==JobStatus.QUEUED))continue;
   storage.delete(asset);for(var job:linked){if(job.getOutputRelativePath()!=null)Files.deleteIfExists(storage.resolve(job.getOutputRelativePath()));job.setResultJson(null);job.setOutputRelativePath(null);jobs.save(job);}
  }catch(Exception e){log.warn("retention_cleanup_failed asset_id={} error={}",asset.getId(),e.getClass().getSimpleName());}
  sessions.findAll().stream().filter(s->!s.getExpiresAt().isAfter(Instant.now())).forEach(sessions::delete);
 }
}
