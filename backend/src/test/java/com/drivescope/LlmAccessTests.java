package com.drivescope;
import com.drivescope.service.WorkerClient;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import static org.mockito.Mockito.*;
import static org.mockito.ArgumentMatchers.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;
@SpringBootTest @AutoConfigureMockMvc
class LlmAccessTests {
 @Autowired MockMvc mvc;@Autowired ObjectMapper mapper;@MockBean WorkerClient worker;
 String login(String user)throws Exception{return mapper.readTree(mvc.perform(post("/api/auth/login").contentType(MediaType.APPLICATION_JSON).content("{\"username\":\""+user+"\",\"password\":\"12345\"}")).andExpect(status().isOk()).andReturn().getResponse().getContentAsString()).path("token").asText();}
 @Test void onlyAdminMayConfigureLlm()throws Exception{
  String config="{\"provider\":\"ark\",\"model\":\"unit-test-model\",\"apiKey\":\"unit-test-key\",\"enabled\":true}";
  mvc.perform(put("/api/llm/config").header("Authorization","Bearer "+login("driver")).contentType(MediaType.APPLICATION_JSON).content(config)).andExpect(status().isForbidden());
  verifyNoInteractions(worker);
  when(worker.request(eq("/llm/config"),any())).thenReturn(mapper.readTree("{\"ready\":true,\"hasApiKey\":true}"));
  mvc.perform(put("/api/llm/config").header("Authorization","Bearer "+login("admin")).contentType(MediaType.APPLICATION_JSON).content(config)).andExpect(status().isOk()).andExpect(jsonPath("$.apiKey").doesNotExist());
 }
 @Test void statusRequiresLoginAndReturnsUnavailableExplicitly()throws Exception{
  mvc.perform(get("/api/llm/status")).andExpect(status().isForbidden());
  when(worker.request("/llm/status",null)).thenThrow(new java.io.IOException("worker offline"));
  mvc.perform(get("/api/llm/status").header("Authorization","Bearer "+login("driver"))).andExpect(status().isServiceUnavailable()).andExpect(jsonPath("$.ready").value(false));
 }
}
