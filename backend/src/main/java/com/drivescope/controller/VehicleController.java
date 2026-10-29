package com.drivescope.controller;
import com.drivescope.domain.*;
import com.drivescope.repository.*;
import com.drivescope.security.CurrentUser;
import com.drivescope.service.*;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;
import org.springframework.transaction.annotation.Transactional;
import java.time.Instant;
import java.util.*;
@RestController @RequestMapping("/api/vehicles") @RequiredArgsConstructor
public class VehicleController {
 private final VehicleRepository vehicles;private final UserRepository users;private final VehicleBindingRepository bindings;
 private final VehicleModelRepository vehicleModels;
 private final BusinessAccess access;private final AuditService audit;private final PasswordEncoder encoder;
 public record Register(@NotBlank @Size(max=100) String vehicleCode,@NotBlank @Size(max=100) String modelName,@Size(min=17,max=17) String vin,@Size(max=30) String licensePlate,@Size(max=100) String brand,@Min(1900) @Max(2100) Integer modelYear,@Size(max=2000) String notes,UUID vehicleModelId){}
 public record Update(@NotBlank @Size(max=100) String modelName,@Size(min=17,max=17) String vin,@Size(max=30) String licensePlate,@Size(max=100) String brand,@Min(1900) @Max(2100) Integer modelYear,@NotBlank String operationalStatus,@Size(max=2000) String notes,UUID vehicleModelId){}
 public record ModelInput(@NotBlank @Size(max=60) String modelCode,@NotBlank @Size(max=100) String brand,@NotBlank @Size(max=100) String modelName,@Min(1900) @Max(2100) Integer modelYear,@Size(max=60) String bodyStyle,@Size(max=60) String powertrain,@Min(1) @Max(100) Integer seats,@NotBlank String analysisModelKey,@Size(max=2000) String notes){}
 public record ModelView(UUID id,String modelCode,String brand,String modelName,Integer modelYear,String bodyStyle,String powertrain,Integer seats,String analysisModelKey,String notes,long vehicleCount,long driverCount){}
 public record Bind(@NotBlank String vehicleCode,@NotBlank String organization,@NotBlank String bindingCode){}
 public record Transfer(@NotBlank String reason){}
 public record VehicleView(UUID id,String vehicleCode,String modelName,String manufacturer,String ownerName,UUID ownerId,String vin,String licensePlate,String brand,Integer modelYear,String operationalStatus,String notes,Instant createdAt,UUID vehicleModelId,String modelCode) {
  static VehicleView from(Vehicle v,AppUser viewer){boolean staff=Set.of(UserRole.ADMIN,UserRole.ENTERPRISE_ADMIN).contains(viewer.getRole());return new VehicleView(v.getId(),v.getVehicleCode(),v.getModelName(),v.getManufacturerOrganization(),v.getOwner()==null?"Unbound":v.getOwner().getDisplayName(),v.getOwner()==null?null:v.getOwner().getId(),staff?v.getVin():null,staff?v.getLicensePlate():null,v.getBrand(),v.getModelYear(),v.getOperationalStatus(),staff?v.getNotes():null,v.getCreatedAt(),v.getVehicleModel()==null?null:v.getVehicleModel().getId(),v.getVehicleModel()==null?null:v.getVehicleModel().getModelCode());}
 }
 private ModelView modelView(VehicleModel m){return new ModelView(m.getId(),m.getModelCode(),m.getBrand(),m.getModelName(),m.getModelYear(),m.getBodyStyle(),m.getPowertrain(),m.getSeats(),m.getAnalysisModelKey(),m.getNotes(),vehicles.countByVehicleModelId(m.getId()),vehicles.countDistinctOwnerByVehicleModelIdAndOwnerIsNotNull(m.getId()));}
 @GetMapping("/models") public List<ModelView> models(){AppUser u=CurrentUser.require();return vehicleModels.findAll().stream().filter(m->u.getRole()==UserRole.ADMIN||access.inOrganization(u,m.getOrganization())||(u.getRole()==UserRole.DRIVER&&vehicles.findByOwnerIdOrderByCreatedAtDesc(u.getId()).stream().anyMatch(v->v.getVehicleModel()!=null&&v.getVehicleModel().getId().equals(m.getId())))).map(this::modelView).toList();}
 @PostMapping("/models") @Transactional public ModelView createModel(@Valid @RequestBody ModelInput r){AppUser u=access.role(UserRole.ENTERPRISE_ADMIN);if(vehicleModels.findByOrganizationAndModelCode(u.getOrganization(),r.modelCode().trim()).isPresent())throw new IllegalArgumentException("Model code already exists");VehicleModel m=new VehicleModel();m.setOrganization(u.getOrganization());applyModel(m,r);vehicleModels.save(m);audit.record(u,u.getOrganization(),"VEHICLE_MODEL_CREATE",m.getId(),m.getBrand()+" "+m.getModelName());return modelView(m);}
 @PutMapping("/models/{id}") @Transactional public ModelView updateModel(@PathVariable UUID id,@Valid @RequestBody ModelInput r){AppUser u=access.role(UserRole.ENTERPRISE_ADMIN);VehicleModel m=vehicleModels.findById(id).orElseThrow();access.organization(u,m.getOrganization());applyModel(m,r);vehicleModels.save(m);audit.record(u,u.getOrganization(),"VEHICLE_MODEL_UPDATE",id,m.getModelCode());return modelView(m);}
 private void applyModel(VehicleModel m,ModelInput r){if(!Set.of("organization-default","yolov8n","yolo-llm").contains(r.analysisModelKey()))throw new IllegalArgumentException("Unsupported analysis model");m.setModelCode(r.modelCode().trim().toUpperCase());m.setBrand(r.brand().trim());m.setModelName(r.modelName().trim());m.setModelYear(r.modelYear());m.setBodyStyle(r.bodyStyle());m.setPowertrain(r.powertrain());m.setSeats(r.seats());m.setAnalysisModelKey(r.analysisModelKey());m.setNotes(r.notes());}
 @GetMapping public List<VehicleView> list() {AppUser u=CurrentUser.require();return vehicles.findAll().stream().filter(v->u.getRole()==UserRole.ADMIN||(u.getRole()==UserRole.DRIVER?v.getOwner()!=null&&v.getOwner().getId().equals(u.getId()):access.inOrganization(u,v.getManufacturerOrganization()))).map(v->VehicleView.from(v,u)).toList();}
 @PostMapping @Transactional public Object register(@Valid @RequestBody Register r) {
  AppUser u=access.role(UserRole.ENTERPRISE_ADMIN);if(u.getEnterprise()==null)throw new IllegalArgumentException("Missing organization membership");
  if(vehicles.findByVehicleCode(r.vehicleCode().trim()).isPresent())throw new IllegalArgumentException("Vehicle ID is already registered");
  Vehicle v=new Vehicle();v.setVehicleCode(r.vehicleCode().trim());apply(v,r.modelName(),r.vin(),r.licensePlate(),r.brand(),r.modelYear(),"ACTIVE",r.notes());v.setManufacturerOrganization(u.getOrganization());assignModel(v,r.vehicleModelId(),u);String code=UUID.randomUUID().toString();v.setBindingCodeHash(encoder.encode(code));vehicles.save(v);audit.record(u,u.getOrganization(),"VEHICLE_REGISTER",v.getId(),"Register vehicle");return Map.of("vehicle",VehicleView.from(v,u),"bindingCode",code);
 }
 private void assignModel(Vehicle v,UUID modelId,AppUser u){if(modelId==null){v.setVehicleModel(null);return;}VehicleModel m=vehicleModels.findById(modelId).orElseThrow();access.organization(u,m.getOrganization());v.setVehicleModel(m);v.setBrand(m.getBrand());v.setModelName(m.getModelName());v.setModelYear(m.getModelYear());}
 private void apply(Vehicle v,String model,String vin,String plate,String brand,Integer year,String status,String notes){if(!Set.of("ACTIVE","MAINTENANCE","RETIRED","INACTIVE").contains(status))throw new IllegalArgumentException("Invalid vehicle status");v.setModelName(model.trim());v.setVin(vin==null||vin.isBlank()?null:vin.trim().toUpperCase());v.setLicensePlate(plate==null?null:plate.trim());v.setBrand(brand==null?null:brand.trim());v.setModelYear(year);v.setOperationalStatus(status);v.setNotes(notes);}
 @PutMapping("/{id}") @Transactional public VehicleView update(@PathVariable UUID id,@Valid @RequestBody Update r){AppUser u=access.role(UserRole.ENTERPRISE_ADMIN);Vehicle v=vehicles.findById(id).orElseThrow();access.organization(u,v.getManufacturerOrganization());apply(v,r.modelName(),r.vin(),r.licensePlate(),r.brand(),r.modelYear(),r.operationalStatus(),r.notes());assignModel(v,r.vehicleModelId(),u);vehicles.save(v);audit.record(u,u.getOrganization(),"VEHICLE_UPDATE",id,"status="+r.operationalStatus());return VehicleView.from(v,u);}
 @PostMapping("/bind") @Transactional public VehicleView bind(@Valid @RequestBody Bind r) {
  AppUser u=access.role(UserRole.DRIVER);Vehicle v=vehicles.findByVehicleCode(r.vehicleCode().trim()).orElseThrow(()->new IllegalArgumentException("Vehicle or binding code is invalid"));
  if(v.getOwner()!=null||!v.getManufacturerOrganization().equals(r.organization())||v.getBindingCodeHash()==null||!encoder.matches(r.bindingCode(),v.getBindingCodeHash()))throw new IllegalArgumentException("Vehicle is already bound, or organization/binding code does not match");
  v.setOwner(u);v.setBindingCodeHash(null);vehicles.saveAndFlush(v);VehicleBinding b=new VehicleBinding();b.setVehicle(v);b.setDriver(u);b.setOrganization(v.getManufacturerOrganization());bindings.save(b);audit.record(u,v.getManufacturerOrganization(),"VEHICLE_BIND",v.getId(),"Driver initiated binding with a one-time code and passed system verification");return VehicleView.from(v,u);
 }
 @PostMapping("/{id}/transfer") @Transactional public Object transfer(@PathVariable UUID id,@Valid @RequestBody Transfer r) {
  AppUser u=access.role(UserRole.ENTERPRISE_ADMIN);Vehicle v=vehicles.findById(id).orElseThrow();access.organization(u,v.getManufacturerOrganization());
  if(v.getOwner()!=null && bindings.findAll().stream().noneMatch(b->b.getVehicle().getId().equals(id)&&b.getEndedAt()==null)) {VehicleBinding old=new VehicleBinding();old.setVehicle(v);old.setDriver(v.getOwner());old.setOrganization(v.getManufacturerOrganization());old.setCreatedAt(v.getCreatedAt());old.setEndedAt(Instant.now());bindings.save(old);}
  bindings.findAll().stream().filter(b->b.getVehicle().getId().equals(id)&&b.getEndedAt()==null).forEach(b->{b.setEndedAt(Instant.now());bindings.save(b);});
  String code=UUID.randomUUID().toString();v.setOwner(null);v.setBindingCodeHash(encoder.encode(code));vehicles.saveAndFlush(v);audit.record(u,v.getManufacturerOrganization(),"VEHICLE_TRANSFER",id,r.reason());return Map.of("vehicle",VehicleView.from(v,u),"bindingCode",code);
 }
}
