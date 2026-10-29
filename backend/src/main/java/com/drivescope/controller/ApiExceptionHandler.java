package com.drivescope.controller;
import org.springframework.http.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.web.bind.annotation.*;
import java.time.Instant;
import java.util.*;

@RestControllerAdvice
public class ApiExceptionHandler {
    @ExceptionHandler({org.springframework.dao.DataIntegrityViolationException.class,org.springframework.orm.ObjectOptimisticLockingFailureException.class}) @ResponseStatus(HttpStatus.CONFLICT)
    Map<String,Object> conflict(Exception e){return Map.of("error","Data was modified or duplicated. Refresh and try again.");}
    @ExceptionHandler(org.springframework.security.authentication.BadCredentialsException.class) @ResponseStatus(HttpStatus.UNAUTHORIZED)
    Map<String,Object> auth(Exception e){return Map.of("error","Invalid username or password");}
    @ExceptionHandler(org.springframework.web.bind.MethodArgumentNotValidException.class) @ResponseStatus(HttpStatus.BAD_REQUEST)
    Map<String,Object> validation(Exception e){return Map.of("error","Complete all required valid fields");}
    @ExceptionHandler({IllegalArgumentException.class,NoSuchElementException.class}) @ResponseStatus(HttpStatus.BAD_REQUEST)
    Map<String,Object> bad(Exception e){return Map.of("timestamp",Instant.now(),"error",e.getMessage()==null?"Invalid request":e.getMessage());}
    @ExceptionHandler(AccessDeniedException.class) @ResponseStatus(HttpStatus.FORBIDDEN)
    Map<String,Object> denied(Exception e){return Map.of("timestamp",Instant.now(),"error","No permission to access this resource");}
}
