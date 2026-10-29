package com.drivescope.service;
import com.fasterxml.jackson.databind.*;
import org.springframework.stereotype.Service;
import org.springframework.beans.factory.annotation.Value;
import lombok.RequiredArgsConstructor;
import java.net.URI;
import java.net.http.*;
import java.nio.file.*;
import java.time.Duration;
@Service @RequiredArgsConstructor
public class WorkerClient {
 private final ObjectMapper mapper;
 @Value("${drivescope.worker-url:http://127.0.0.1:8090}") private String url;
 public String token() throws java.io.IOException {
  String env=System.getenv("DRIVESCOPE_WORKER_TOKEN");
  if(env!=null&&!env.isBlank())return env;
  return Files.readString(Path.of("../.local/worker.token")).trim();
 }
 public JsonNode request(String path,Object body)throws Exception {
  var builder=HttpRequest.newBuilder(URI.create(url+path)).timeout(Duration.ofSeconds(8)).header("X-Worker-Token",token());
  if(body!=null)builder.header("Content-Type","application/json").POST(HttpRequest.BodyPublishers.ofString(mapper.writeValueAsString(body)));
  var response=HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(2)).build().send(builder.build(),HttpResponse.BodyHandlers.ofString());
  var json=mapper.readTree(response.body());
  if(response.statusCode()!=200)throw new IllegalArgumentException(json.path("error").asText("Model service request failed"));
  return json;
 }
}
