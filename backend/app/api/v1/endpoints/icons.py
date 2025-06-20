"""
图标管理相关的API路由
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.deps import get_current_user
from app.core.logging import get_logger
from app.models.user import User

router = APIRouter()
logger = get_logger(__name__)


class IconSearchRequest(BaseModel):
    """图标搜索请求"""
    queries: List[str]
    limit: int = 5
    categories: Optional[List[str]] = None


class IconResponse(BaseModel):
    """图标响应"""
    path: str
    name: str
    category: str
    similarity_score: float
    keywords: List[str]


class IconSearchResponse(BaseModel):
    """图标搜索响应"""
    icons: List[IconResponse]


@router.post("/search", response_model=IconSearchResponse)
async def search_icons(
    request: IconSearchRequest,
    current_user: User = Depends(get_current_user),
) -> IconSearchResponse:
    """搜索图标"""
    
    # TODO: 在实际实现中，这里会使用向量数据库进行语义搜索
    # 当前返回模拟数据以匹配API文档格式
    
    mock_icons = [
        IconResponse(
            path="/assets/icons/document.svg",
            name="document",
            category="office",
            similarity_score=0.92,
            keywords=["文档", "文件", "纸张", "报告"]
        ),
        IconResponse(
            path="/assets/icons/chart.svg",
            name="chart",
            category="business",
            similarity_score=0.85,
            keywords=["图表", "数据", "分析", "统计"]
        ),
        IconResponse(
            path="/assets/icons/presentation.svg",
            name="presentation",
            category="office",
            similarity_score=0.88,
            keywords=["演示", "幻灯片", "PPT", "展示"]
        )
    ]
    
    # 根据类别过滤
    if request.categories:
        filtered_icons = [icon for icon in mock_icons if icon.category in request.categories]
    else:
        filtered_icons = mock_icons
    
    # 限制返回数量
    result_icons = filtered_icons[:request.limit]
    
    logger.info(
        message="图标搜索",
        extra_data={
            "queries": request.queries,
            "categories": request.categories,
            "result_count": len(result_icons)
        },
        user_id=str(current_user.id),
        operation="icon_search"
    )
    
    return IconSearchResponse(icons=result_icons)


@router.get("/categories")
async def get_icon_categories() -> Dict[str, Any]:
    """获取图标分类"""
    
    categories = [
        "office",
        "business",
        "education",
        "technology",
        "healthcare",
        "social"
    ]
    
    logger.info(
        message="获取图标分类",
        extra_data={"categories_count": len(categories)},
        operation="get_icon_categories"
    )
    
    return {
        "categories": categories
    } 