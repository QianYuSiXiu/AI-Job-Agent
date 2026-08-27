
"""
【模块名称】：岗位匹配 API 控制器
【对应概念】：相当于 Spring Boot 中的 RagController (@RestController)
"""
from fastapi import APIRouter
from app.schemas import JobAnalyzeRequest, JobAnalyzeResponse
from app.services.analyzer import analyze_job_match

# 1. 创建子路由实例
# prefix：指定子路由的公共前缀
# prefix="/job" : 该文件内的所以接口都会自动加上这个为开头
# tags：指定子路由的标签，用于在文档中分类显示
router = APIRouter(prefix="/job",tags=["岗位匹配模块"])

@router.post("/anallyze", response_model=JobAnalyzeResponse)
def analyze_job(payload: JobAnalyzeRequest):
    """
    【接口描述】
    【最终访问路径】 ： POST/api/v1/job/analyze
    """
    return analyze_job_match(payload)



