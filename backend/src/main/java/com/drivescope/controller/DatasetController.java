package com.drivescope.controller;
import com.drivescope.service.NuScenesImportService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import org.springframework.core.io.FileSystemResource;
import org.springframework.http.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;
@RestController @RequestMapping("/api/datasets") @RequiredArgsConstructor
public class DatasetController {
 private final NuScenesImportService dataset;
 @GetMapping("/scenes") public Object scenes()throws Exception{return dataset.scenes();}
 @GetMapping("/scenes/{token}/frames") public Object frames(@PathVariable String token)throws Exception{return dataset.frames(token);}
 @GetMapping("/samples/{token}") public Object sample(@PathVariable String token)throws Exception{return dataset.sample(token);}
 @GetMapping("/samples/{token}/sensors") public Object sensors(@PathVariable String token)throws Exception{return dataset.sensorSummary(token);}
 @GetMapping("/media/{token}") public ResponseEntity<FileSystemResource> media(@PathVariable String token)throws Exception{return ResponseEntity.ok().contentType(MediaType.IMAGE_JPEG).cacheControl(CacheControl.noStore()).body(new FileSystemResource(dataset.media(token)));}
}
