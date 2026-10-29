package com.drivescope.service;
import com.drivescope.domain.*;
import com.drivescope.repository.AuditEventRepository;
import lombok.RequiredArgsConstructor;
import org.slf4j.MDC;
import org.springframework.stereotype.Service;
@Service @RequiredArgsConstructor
public class AuditService {
 private final AuditEventRepository events;
 public void record(AppUser user,String org,String action,Object id,String detail) {
  AuditEvent e=new AuditEvent(); e.setActorId(user.getId()); e.setActorName(user.getUsername());e.setOrganization(org);
  e.setAction(action);e.setResourceId(String.valueOf(id));e.setDetail(detail);e.setRequestId(MDC.get("requestId"));events.save(e);
 }
}
