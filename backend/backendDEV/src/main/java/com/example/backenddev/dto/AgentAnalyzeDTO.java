package com.example.backenddev.dto;

import com.fasterxml.jackson.annotation.JsonAlias;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

import java.util.List;

@Data
public class AgentAnalyzeDTO {

    public static class Request {                // 请求参数类
        // 兼容 resumeText 和 resume_text
        @JsonProperty("resume_text")
        @JsonAlias({"resumeText", "resume_text"})
        private String resumeText;

        // 兼容 jdText 和 jd_text 和 jobText
        @JsonProperty("jd_text")
        @JsonAlias({"jdText", "jd_text", "jobText"})
        private String jdText;

    }

    public static class Response {               // 响应参数类
        @JsonProperty("match_score")
        @JsonAlias({"matchScore", "match_score"})
        private Integer matchScore;

        // 新增“缺失技能工具”提示
        @JsonProperty("missing_skills")
        @JsonAlias({"missingSkills", "missing_skills"})
        private List<String> missingSkills;

        @JsonProperty("suggestions")
        private List<String> suggestions;
    }
}