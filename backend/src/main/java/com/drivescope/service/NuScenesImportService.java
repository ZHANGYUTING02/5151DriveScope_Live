package com.drivescope.service;
import com.drivescope.config.StorageProperties;
import com.drivescope.domain.*;
import com.drivescope.repository.MediaAssetRepository;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.boot.CommandLineRunner;
import org.springframework.core.annotation.Order;
import org.slf4j.*;
import java.nio.file.*;
import java.util.*;
import java.io.IOException;
@Service @Order(2) @RequiredArgsConstructor
public class NuScenesImportService implements CommandLineRunner {
 private final StorageProperties properties;private final MediaAssetRepository assets;private final ObjectMapper mapper;
 private static final Logger log=LoggerFactory.getLogger(NuScenesImportService.class);
 private final Map<String,Map<String,JsonNode>> tables=new HashMap<>();
 private final Map<String,List<JsonNode>> frames=new HashMap<>(),cameras=new HashMap<>(),annotations=new HashMap<>();
 private boolean loaded;
 public Path root(){return Path.of(properties.storageRoot()).toAbsolutePath().normalize().resolve("builtin/nuscenes/v1.0-mini");}
 public synchronized void load() throws IOException {
  if(loaded)return;
  if(!Files.isRegularFile(root().resolve("v1.0-mini/scene.json")))throw new IllegalArgumentException("nuScenes data is not ready. Run scripts/prepare_dataset.py");
  tables.clear();frames.clear();cameras.clear();annotations.clear();
  for(String table:List.of("scene","sample","sample_data","sample_annotation","instance","category","sensor","calibrated_sensor","ego_pose")) {
   Map<String,JsonNode> index=new LinkedHashMap<>();for(JsonNode n:mapper.readTree(root().resolve("v1.0-mini/"+table+".json").toFile())) index.put(n.path("token").asText(),n);tables.put(table,index);
  }
  for(JsonNode n:tables.get("sample").values()) frames.computeIfAbsent(n.path("scene_token").asText(),k->new ArrayList<>()).add(n);
  frames.values().forEach(list->list.sort(Comparator.comparingLong(n->n.path("timestamp").asLong())));
  for(JsonNode n:tables.get("sample_data").values()) if(n.path("is_key_frame").asBoolean() && n.path("filename").asText().startsWith("samples/CAM_")) cameras.computeIfAbsent(n.path("sample_token").asText(),k->new ArrayList<>()).add(n);
  for(JsonNode n:tables.get("sample_annotation").values()) annotations.computeIfAbsent(n.path("sample_token").asText(),k->new ArrayList<>()).add(n);
  loaded=true;log.info("dataset=v1.0-mini scenes={} samples={}",tables.get("scene").size(),tables.get("sample").size());
 }
 public void run(String... args)throws Exception{if(Files.isRegularFile(root().resolve("v1.0-mini/scene.json")))importMini();}
 public synchronized int importMini()throws IOException{
  load();int created=0;Set<String> existing=new HashSet<>();assets.findAll().stream().filter(a->"v1.0-mini".equals(a.getDatasetVersion())).forEach(a->existing.add(a.getSceneToken()));
  for(JsonNode scene:tables.get("scene").values())if(!existing.contains(scene.path("token").asText())){MediaAsset a=new MediaAsset();a.setOriginalName(scene.path("name").asText());a.setRelativePath("builtin/nuscenes/v1.0-mini/scenes/"+scene.path("token").asText());a.setContentType("application/x-nuscenes-scene");a.setType(AssetType.NUSCENES_SCENE);a.setScope(AssetScope.BUILTIN);a.setDatasetVersion("v1.0-mini");a.setSceneToken(scene.path("token").asText());assets.save(a);created++;}return created;
 }
 public List<JsonNode> scenes()throws IOException{load();return List.copyOf(tables.get("scene").values());}
 public JsonNode get(String table,String token)throws IOException{load();JsonNode n=tables.get(table).get(token);if(n==null)throw new NoSuchElementException("Data record does not exist");return n;}
 public List<JsonNode> frames(String token)throws IOException{get("scene",token);return List.copyOf(frames.getOrDefault(token,List.of()));}
 public ObjectNode sample(String token)throws IOException {
  JsonNode original=get("sample",token);ObjectNode out=original.deepCopy();ArrayNode cams=out.putArray("cameras");
  for(JsonNode n:cameras.getOrDefault(token,List.of())){JsonNode cal=get("calibrated_sensor",n.path("calibrated_sensor_token").asText());ObjectNode camera=cams.addObject();camera.put("token",n.path("token").asText());camera.put("channel",get("sensor",cal.path("sensor_token").asText()).path("channel").asText());camera.put("url","/api/datasets/media/"+n.path("token").asText());camera.put("width",n.path("width").asInt());camera.put("height",n.path("height").asInt());}
  ArrayNode anns=out.putArray("annotations");for(JsonNode n:annotations.getOrDefault(token,List.of())){ObjectNode ann=n.deepCopy();String category=get("instance",n.path("instance_token").asText()).path("category_token").asText();ann.put("category",get("category",category).path("name").asText());anns.add(ann);}
  out.put("source","nuScenes ground truth - dataset labels, not model predictions");return out;
 }
 public Path media(String token)throws IOException{JsonNode data=get("sample_data",token);if(!data.path("filename").asText().startsWith("samples/CAM_"))throw new IllegalArgumentException("Only keyframe camera images are supported");Path path=root().resolve(data.path("filename").asText()).normalize();if(!path.startsWith(root())||!Files.isRegularFile(path)||!path.toRealPath().startsWith(root().toRealPath()))throw new IllegalArgumentException("Image file is missing or path is invalid");return path;}
 public Path firstCamera(String sceneToken)throws IOException{String sample=get("scene",sceneToken).path("first_sample_token").asText();for(JsonNode cam:cameras.getOrDefault(sample,List.of())){JsonNode cal=get("calibrated_sensor",cam.path("calibrated_sensor_token").asText());if(get("sensor",cal.path("sensor_token").asText()).path("channel").asText().equals("CAM_FRONT"))return media(cam.path("token").asText());}throw new IllegalArgumentException("Scene is missing the front camera");}
 public ObjectNode summary(String sceneToken)throws IOException{JsonNode scene=get("scene",sceneToken);ObjectNode out=mapper.createObjectNode();out.put("mode","dataset-ground-truth");out.put("modelVersion","nuScenes-v1.0-mini-annotations");out.put("notice","Dataset label statistics, not model predictions");out.set("scene",scene);out.put("frameCount",frames(sceneToken).size());Map<String,Integer> counts=new TreeMap<>();for(JsonNode frame:frames(sceneToken))for(JsonNode ann:sample(frame.path("token").asText()).path("annotations"))counts.merge(ann.path("category").asText(),1,Integer::sum);out.set("annotationCounts",mapper.valueToTree(counts));out.put("countMeaning","Cumulative labels across frames, not unique object count");return out;}
}
