"""
【模块名称】：FastAPI 容器启动主入口
【对应概念】：相当于 Spring Boot 带有 @SpringBootApplication 的启动类
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.api import api_router  # 引入汇总好的全局路由器]

# 1.初始化FastAPI容器
"""
 创建了Fast API应用对象
 同时内部开启了OpenAI Schema生成能力+Swagger UI页面支持
 所以启动后，访问localhost:8000/docs，FastAPI动态生成Swagger UI
"""
app = FastAPI(title="AI Job Agent Engine")

app.add_middleware(
   CORSMiddleware,
   allow_origins=[
       "http://localhost:5173",
       "http://127.0.0.1:5173",
       "http://localhost:4173",
       "http://127.0.0.1:4173",
   ],
   allow_credentials=True,
   allow_methods=["*"],
   allow_headers=["*"],
)

# 将全局路由汇聚节点一次性挂在到主app上
# prefix 的值会自动为下面所有接口补充 “”内的前缀
# 类似spring boot的@RequestMapping
app.include_router(api_router,prefix="/api/v1")



# 基础健康检查接口（不在/api/v1路径下）
@app.get("/health")
def health_check():
   return {"status":"ok","service":"agent-engine"}

# 本地启动逻辑
if __name__ == '__main__':
    import uvicorn
    uvicorn.run("app.main:app",host="0.0.0.0",port=8000,reload=True)
