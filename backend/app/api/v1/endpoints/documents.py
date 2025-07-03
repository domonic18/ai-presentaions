"""
基础文档管理API接口
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.document import (
    BaseDocumentCreate,
    BaseDocumentUpdate,
    BaseDocumentResponse,
    BaseDocumentListResponse
)
from app.services.document import BaseDocumentService
from app.utils.logging_utils import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/", response_model=BaseDocumentListResponse)
async def get_documents(
    skip: int = Query(0, ge=0, description="跳过的文档数量"),
    limit: int = Query(10, ge=1, le=100, description="返回的文档数量"),
    document_type: Optional[str] = Query(None, description="文档类型过滤"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    is_public: Optional[bool] = Query(None, description="是否只显示公开文档"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户的文档列表"""
    logger.info(f"获取用户文档列表: user_id={current_user.id}, skip={skip}, limit={limit}")
    
    service = BaseDocumentService(db)
    
    # 将字符串类型转换为枚举类型
    doc_type_enum = None
    if document_type:
        from app.models.document import DocumentType
        doc_type_enum = DocumentType(document_type)
    
    # 调用service方法（暂时不支持search和is_public过滤）
    documents, total = await service.get_user_documents(
        user_id=current_user.id,
        document_type=doc_type_enum,
        skip=skip,
        limit=limit
    )
    
    result = BaseDocumentListResponse(
        documents=documents,
        total=total
    )
    
    logger.info(f"成功获取文档列表: total={result.total}, count={len(result.documents)}")
    return result


@router.post("/", response_model=BaseDocumentResponse, status_code=201)
async def create_document(
    document_data: BaseDocumentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建新的基础文档"""
    logger.info(f"创建文档: user_id={current_user.id}, title={document_data.title}, type={document_data.type}")
    
    service = BaseDocumentService(db)
    document = await service.create_document(document_data, current_user.id)
    
    logger.info(f"成功创建文档: document_id={document.id}")
    return document


@router.get("/{document_id}", response_model=BaseDocumentResponse)
async def get_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取文档详情"""
    logger.info(f"获取文档详情: document_id={document_id}, user_id={current_user.id}")
    
    service = BaseDocumentService(db)
    document = await service.get_document_by_id(document_id, current_user.id)
    
    logger.info(f"成功获取文档详情: document_id={document.id}")
    return document


@router.put("/{document_id}", response_model=BaseDocumentResponse)
async def update_document(
    document_id: str,
    update_data: BaseDocumentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新文档信息"""
    logger.info(f"更新文档: document_id={document_id}, user_id={current_user.id}")
    
    service = BaseDocumentService(db)
    document = await service.update_document(document_id, update_data, current_user.id)
    
    logger.info(f"成功更新文档: document_id={document.id}")
    return document


@router.delete("/{document_id}", status_code=204)
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """删除文档"""
    logger.info(f"删除文档: document_id={document_id}, user_id={current_user.id}")
    
    service = BaseDocumentService(db)
    await service.delete_document(document_id, current_user.id)
    
    logger.info(f"成功删除文档: document_id={document_id}")


@router.get("/public/list", response_model=BaseDocumentListResponse)
async def get_public_documents(
    skip: int = Query(0, ge=0, description="跳过的文档数量"),
    limit: int = Query(10, ge=1, le=100, description="返回的文档数量"),
    document_type: Optional[str] = Query(None, description="文档类型过滤"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    db: AsyncSession = Depends(get_db)
):
    """获取公开文档列表（无需认证）"""
    logger.info(f"获取公开文档列表: skip={skip}, limit={limit}")
    
    service = BaseDocumentService(db)
    
    # 将字符串类型转换为枚举类型
    doc_type_enum = None
    if document_type:
        from app.models.document import DocumentType
        doc_type_enum = DocumentType(document_type)
    
    # 调用service方法（暂时不支持search过滤）
    documents, total = await service.get_public_documents(
        document_type=doc_type_enum,
        skip=skip,
        limit=limit
    )
    
    result = BaseDocumentListResponse(
        documents=documents,
        total=total
    )
    
    logger.info(f"成功获取公开文档列表: total={result.total}, count={len(result.documents)}")
    return result


# 收藏相关的子路由
@router.post("/{document_id}/favorite", status_code=201)
async def add_favorite(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """添加文档收藏"""
    logger.info(f"添加收藏: document_id={document_id}, user_id={current_user.id}")
    
    from app.services.favorite import FavoriteDocumentService
    from app.schemas.favorite import FavoriteDocumentCreate
    
    service = FavoriteDocumentService(db)
    create_data = FavoriteDocumentCreate(document_id=document_id)
    favorite = await service.add_favorite(create_data, current_user.id)
    
    logger.info(f"成功添加收藏: favorite_id={favorite.id}")
    return {"message": "收藏成功", "favorite_id": favorite.id}


@router.delete("/{document_id}/favorite", status_code=204)
async def remove_favorite(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """移除文档收藏"""
    logger.info(f"移除收藏: document_id={document_id}, user_id={current_user.id}")
    
    from app.services.favorite import FavoriteDocumentService
    
    service = FavoriteDocumentService(db)
    await service.remove_favorite(document_id, current_user.id)
    
    logger.info(f"成功移除收藏: document_id={document_id}")


@router.get("/{document_id}/favorite/status")
async def check_favorite_status(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """检查文档收藏状态"""
    from app.services.favorite import FavoriteDocumentService
    
    service = FavoriteDocumentService(db)
    is_favorited = await service.check_favorite_status(document_id, current_user.id)
    
    return {"is_favorited": is_favorited}


@router.get("/favorites/list", response_model=List[BaseDocumentResponse])
async def get_favorite_documents(
    skip: int = Query(0, ge=0, description="跳过的收藏数量"),
    limit: int = Query(10, ge=1, le=100, description="返回的收藏数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户收藏的文档列表"""
    logger.info(f"获取收藏文档列表: user_id={current_user.id}, skip={skip}, limit={limit}")
    
    from app.services.favorite import FavoriteDocumentService
    
    service = FavoriteDocumentService(db)
    result = await service.get_user_favorites(current_user.id, skip, limit)
    
    # 转换为文档响应格式
    documents = []
    for favorite in result.favorites:
        if favorite.document:
            documents.append(BaseDocumentResponse.model_validate(favorite.document))
    
    logger.info(f"成功获取收藏文档列表: count={len(documents)}")
    return documents 