"""
搜索工具函数
包含搜索相关的通用工具函数
"""

from typing import List, Dict, Any
from app.core.logging import get_logger

logger = get_logger(__name__)


def format_search_results(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    格式化搜索结果
    
    Args:
        results: 原始搜索结果列表
        
    Returns:
        格式化后的搜索结果
    """
    formatted = []
    for result in results:
        try:
            formatted_result = {
                "id": result.get("id", ""),
                "prompt": result.get("prompt", ""),
                "model_name": result.get("model_name", ""),
                "width": result.get("width"),
                "height": result.get("height"),
                "file_size": result.get("file_size"),
                "mime_type": result.get("mime_type", ""),
                "created_at": result.get("created_at"),
                "cos_key": result.get("cos_key"),
                "cos_bucket": result.get("cos_bucket"),
                "cos_region": result.get("cos_region"),
                "access_url": result.get("access_url"),
                "match_type": result.get("match_type", "unknown"),
                "confidence": result.get("confidence", 0.0),
                "score": result.get("score", 0),
                "search_context": result.get("search_context", ""),
                "metadata": result.get("metadata", {})
            }
            formatted.append(formatted_result)
        except Exception as e:
            logger.warning(f"格式化搜索结果失败: {e}")
            continue
    
    return formatted


def generate_search_recommendations(statistics: Dict[str, Any]) -> List[str]:
    """
    生成搜索建议
    
    Args:
        statistics: 搜索统计信息
        
    Returns:
        搜索建议列表
    """
    recommendations = []
    
    # 基于统计数据生成建议
    if not statistics.get("service_enabled", False):
        recommendations.append("建议配置腾讯云MetaInsight服务以获得搜索能力")
    
    if statistics.get("cos_stored_images", 0) == 0:
        recommendations.append("建议将图片存储到COS以使用MetaInsight搜索功能")
    
    cos_percentage = statistics.get("meta_insight_searchable_percentage", 0)
    if cos_percentage < 50:
        recommendations.append("建议将更多图片迁移到COS存储以提升搜索效果")
    
    return recommendations


def validate_search_query(query: str) -> bool:
    """
    验证搜索查询
    
    Args:
        query: 搜索查询
        
    Returns:
        是否有效
    """
    if not query or not query.strip():
        return False
    
    # 检查查询长度
    if len(query.strip()) < 2:
        return False
    
    # 检查是否包含有效字符
    import re
    if not re.search(r'[a-zA-Z0-9\u4e00-\u9fff]', query):
        return False
    
    return True