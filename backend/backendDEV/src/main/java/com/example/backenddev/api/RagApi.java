package com.example.backenddev.api;

import com.example.backenddev.dto.RagQueryDTO;
import com.example.backenddev.service.RagService;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * RESTful API 控制器：只负责接收 HTTP 请求，并调用 Service 业务层
 */
@RestController
@RequiredArgsConstructor
@RequestMapping("/api/v1/rag")
public class RagApi {
    private RagService ragService;
    @Autowired
    public void setRagService(RagService ragService) {
        this.ragService = ragService;
    }

    @PostMapping("/query")
    public RagQueryDTO.Response queryRsume(
            @RequestBody RagQueryDTO.Request request){
        // 调用业务层Service真正执行的网络请求逻辑
        return ragService.queryResume(request);
    }
}
