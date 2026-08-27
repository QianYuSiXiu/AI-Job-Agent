package com.example.backenddev.controller;

import com.example.backenddev.dto.AgentAnalyzeDTO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;


@RestController
@RequiredArgsConstructor
@RequestMapping("/api/v1/job")
public class JobController {
    private final RestTemplate restTemplate;
    // Spring：“请建立一个 TCP Socket，向这个网络地址发起请求”
    private static final String FASTAPI_URL =
            "http://localhost:8000/agent/analyze";
    @PostMapping("/analyze")
    public AgentAnalyzeDTO.Response analyze(
            @RequestBody AgentAnalyzeDTO.Request request) {
        // java发起 HTTP POST请求，调用FastAPI接口
        /**
         * 依据 Python 返回的 JSON 结构 制定了 Java 类，
         * 依靠 Java 反射机制 (.class) 告诉 Spring 按照什么蓝图去解析数据，
         * 依靠 Spring RestTemplate
         * 帮我们自动完成了 Java 对象 ➔ JSON ➔ 发请求 ➔ 收 JSON ➔ 转回 Java 对象 的全套复杂操作
         * */
        return restTemplate.postForObject(
                FASTAPI_URL,
                request,
                AgentAnalyzeDTO.Response.class
        );
        // 发去哪？发过去什么？收到的数据怎么解析？

    }
}
