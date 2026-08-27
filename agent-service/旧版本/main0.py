from fastapi import FastAPI
# 从 app 模块中引入定义好的数据契约类与业务处理函数
from 旧版本.schemas_0 import JobAnalyzeRequest, JobAnalyzeResponse
from app.services.analyzer import analyze_job_match

"""
【文件作用】：FastAPI 应用的主入口文件（相当于 Spring Boot 的 BackendApplication + Controller）
【核心技术】：FastAPI 路由管理、Uvicorn Web 容器启动
"""
# 1. 实例化 FastAPI 主应用对象（相当于 Spring Boot 的容器上下文）
app = FastAPI(title="AI Job Agent Engine")

# 2. 健康检查接口 (GET 请求)
@app.get("/health")
def health_check():
    return {"status": "ok", "service": "agent-engine"}

@app.post("/agent/analyze", response_model=JobAnalyzeResponse)
def analyze_job(payload: JobAnalyzeRequest):
    # 阶段1：调用大模型分析
    """
       【作用】：供外部检测当前 Python AI 服务是否存活
       【类比】：相当于 Spring Boot 中的 @GetMapping("/health")
    """
    return analyze_job_match(payload)

# def analyze_mock(payload: JobAnalyzeRequest):
#     # 阶段0：Mock 数据连通性验证
#     return JobAnalyzeResponse(
#         match_score=85,
#         suggestions=[
#             "【Mock数据】增加 Redis 缓存穿透解决经验",
#             "【Mock数据】补充 Kafka 消息积压处理案例"
#         ]
#     )

# 本地启动服务器配置
# 当直接运行该 python 文件时触发以下代码（被其他文件 import 时不会触发）
if __name__ == "__main0__":
    import uvicorn
    # 启动 Uvicorn 高性能 ASGI Web 服务器
    # host="0.0.0.0" : 允许任何网络 IP（包括 Windows 主机和 Docker 容器）访问
    # port=8000     : 监听 8000 端口
    # reload=True   : 开启代码热重载（修改代码后自动重启服务，方便开发调试）
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

