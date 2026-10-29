package com.drivescope.controller;
import com.drivescope.service.*;
import com.drivescope.domain.UserRole;
import com.drivescope.security.CurrentUser;
import com.fasterxml.jackson.databind.JsonNode;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.*;
import java.util.Map;
@RestController @RequestMapping("/api/llm") @RequiredArgsConstructor
public class LlmController {
 private final WorkerClient worker;private final BusinessAccess access;private final AuditService audit;
 public record Configuration(@NotBlank String provider,@Size(max=200) String model,@Size(max=4096) String apiKey,boolean enabled){
  @Override public String toString(){return "LlmConfiguration[credentials redacted]";}
 }
 @GetMapping("/status") public ResponseEntity<?> status(){
  try{return ResponseEntity.ok(worker.request("/llm/status",null));}
  catch(Exception e){return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).body(Map.of("ready",false,"error","Model service is temporarily unavailable. Check Worker status."));}
 }
 @PutMapping("/config") public ResponseEntity<?> configure(@Valid @RequestBody Configuration c){
  var u=access.role(UserRole.ADMIN);
  try{JsonNode result=worker.request("/llm/config",c);audit.record(u,null,"LLM_CONFIGURATION","platform",c.provider()+" / "+c.model()+" enabled="+c.enabled());return ResponseEntity.ok(result);}
  catch(IllegalArgumentException e){return ResponseEntity.badRequest().body(Map.of("error",e.getMessage()));}
  catch(Exception e){return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).body(Map.of("error","Failed to save model configuration. Check Worker."));}
 }
}
