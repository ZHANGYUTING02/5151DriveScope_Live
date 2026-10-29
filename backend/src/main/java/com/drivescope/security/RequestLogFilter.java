package com.drivescope.security;
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.slf4j.*;
import java.io.IOException;
import java.util.UUID;
@Component
public class RequestLogFilter extends OncePerRequestFilter {
 private static final Logger log=LoggerFactory.getLogger(RequestLogFilter.class);
 protected void doFilterInternal(HttpServletRequest req,HttpServletResponse res,FilterChain chain) throws IOException,ServletException {
  String id=UUID.randomUUID().toString(); long start=System.nanoTime();MDC.put("requestId",id);res.setHeader("X-Request-ID",id);
  try {chain.doFilter(req,res);} finally {log.info("request_id={} method={} path={} status={} duration_ms={}",id,req.getMethod(),req.getRequestURI(),res.getStatus(),(System.nanoTime()-start)/1000000);MDC.remove("requestId");}
 }
}
