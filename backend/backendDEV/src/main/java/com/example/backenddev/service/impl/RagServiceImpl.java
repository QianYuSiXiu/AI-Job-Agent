package com.example.backenddev.service.impl;

import com.example.backenddev.dto.RagQueryDTO;
import com.example.backenddev.service.RagService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

/**
 * RAG向量问答业务实现类
 * */
@Service
@RequiredArgsConstructor
public class RagServiceImpl implements RagService {
    private final RestTemplate restTemplate;

    // 指向python FastAPI重构后的RAG问答接口全路径
    private static final String FASTAPI_RAG_URL=
            "http://localhost:8000/api/v1/rag/query";

    @Override
    public RagQueryDTO.Response queryResume(RagQueryDTO.Request request) {
        System.out.println("====== [RagServiceImpl 执行业务逻辑] ======");
        System.out.println("UserId: " + request.getUserId());
        System.out.println("Question: " + request.getQuestion());

        // 执行HTTP跨服务调用
        return restTemplate.postForObject(
                FASTAPI_RAG_URL,
                request,
                RagQueryDTO.Response.class
        );
    }
}
