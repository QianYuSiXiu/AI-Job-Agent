"""
【模块名称】：全局路由中央汇总节点
【核心职责】：统一收拢管理所有 v1 版本的子路由模块
"""
from fastapi import APIRouter
from app.api.v1 import job,rag,agent

# 1. 创建v1版本的统一总路由器
api_router = APIRouter()

# 2. 将各个分支路由模块挂载进来
api_router.include_router(job.router)
api_router.include_router(rag.router)
api_router.include_router(agent.router)