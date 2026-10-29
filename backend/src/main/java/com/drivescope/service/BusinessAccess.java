package com.drivescope.service;
import com.drivescope.domain.*;
import com.drivescope.security.CurrentUser;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.stereotype.Service;
import java.util.*;
@Service
public class BusinessAccess {
 public AppUser role(UserRole... roles) {
  AppUser u=CurrentUser.require();
  if(!Arrays.asList(roles).contains(u.getRole())) throw new AccessDeniedException("Role is not allowed to perform this operation");
  return u;
 }
 public void organization(AppUser u,String org) {
  if(Set.of(UserRole.REVIEWER,UserRole.RESEARCHER).contains(u.getRole())) return;
  if(u.getRole()!=UserRole.ADMIN && (org==null || !org.equals(u.getOrganization()))) throw new AccessDeniedException("Organization does not match");
 }
 public boolean inOrganization(AppUser u,String org) { return org!=null && org.equals(u.getOrganization()); }
}
