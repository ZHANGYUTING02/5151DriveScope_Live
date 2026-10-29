package com.drivescope;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest @AutoConfigureMockMvc
class AuthAndRoleTests {
    @Autowired MockMvc mvc; @Autowired ObjectMapper mapper;
    private String login(String username, String password) throws Exception {
        String json=mvc.perform(post("/api/auth/login").contentType(MediaType.APPLICATION_JSON).content("{\"username\":\""+username+"\",\"password\":\""+password+"\"}"))
            .andExpect(status().isOk()).andReturn().getResponse().getContentAsString();
        return mapper.readTree(json).get("token").asText();
    }
    @Test void driverCannotSeeAdminButAdminCan() throws Exception {
        mvc.perform(get("/api/admin/users").header("Authorization","Bearer "+login("driver","12345"))).andExpect(status().isForbidden());
        mvc.perform(get("/api/admin/users").header("Authorization","Bearer "+login("admin","12345"))).andExpect(status().isOk());
    }
    @Test void anonymousCannotListAssets() throws Exception { mvc.perform(get("/api/assets")).andExpect(status().isForbidden()); }
}
