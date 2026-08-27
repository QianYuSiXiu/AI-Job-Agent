package com.example.backenddev.dto;

import com.fasterxml.jackson.annotation.JsonAlias;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

public class RagQueryDTO {
    // 1. 请求入参DTO

    @Data
    @NoArgsConstructor    // 👈 Lombok 自动帮你生成无参构造 public Request() {}
    @AllArgsConstructor   // 👈 Lombok 自动帮你生成全参构造 public Request(String userId, String question
    public static class Request{
        @JsonProperty("user_id")
        @JsonAlias({"userid","user_id"})
        private String userId;

        @JsonProperty("question")
        private String question;

        /* 用Lombok后就可以不用手写构造方法
        public Request() {}
        public Request(String userId, String question) {
            this.userId = userId;
            this.question = question;
        }

        public String getUserId() { return userId; }
        public void setUserId(String userId) { this.userId = userId; }

        public String getQuestion() { return question; }
        public void setQuestion(String question) { this.question = question; }*/
    }

    // 2. 响应出参DTO
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class Response{
        @JsonProperty("answer")
        private String answer;

        @JsonProperty("retrieved_context")
        @JsonAlias({"retrievedContext","retrieved_context"})
        private String retrievedContext;

    }
}
