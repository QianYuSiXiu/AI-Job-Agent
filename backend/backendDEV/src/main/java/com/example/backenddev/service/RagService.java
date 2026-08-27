package com.example.backenddev.service;

import com.example.backenddev.dto.RagQueryDTO;

/**
 * RAG向量问答业务接口
 * */
public interface RagService {
    /**
     * 检索简历并调用 AI 问答
     * @param request 提问参数
     * @return 最终 AI 生成的答案与召回上下文
     */
    RagQueryDTO.Response queryResume(RagQueryDTO.Request request);

}
