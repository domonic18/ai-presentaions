"""
演示文稿数据访问层
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.sql import and_
from sqlalchemy.sql.functions import count
from sqlalchemy.orm import selectinload

from app.models import Presentation, BaseDocument, CustomTheme, DocumentType
from app.schemas.presentation import PresentationCreate, PresentationUpdate
from app.utils.cuid import generate_cuid
from .base import BaseRepository


class PresentationRepository(BaseRepository):
    """演示文稿Repository"""
    
    @property
    def model(self):
        return Presentation
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    @property
    def model(self):
        return Presentation
    
    async def create_presentation(
        self, 
        create_data: PresentationCreate, 
        user_id: str
    ) -> Presentation:
        """创建演示文稿（包含基础文档）"""
        # 生成ID
        presentation_id = generate_cuid()
        
        # 创建基础文档
        base_document = BaseDocument(
            id=presentation_id,
            title=create_data.title,
            type=DocumentType.PRESENTATION,
            user_id=user_id,
            thumbnail_url=create_data.thumbnail_url,
            is_public=create_data.is_public,
            document_type="PRESENTATION"
        )
        
        # 创建演示文稿
        presentation = Presentation(
            id=presentation_id,
            content=create_data.content,
            theme=create_data.theme,
            image_model=create_data.image_model,
            presentation_style=create_data.presentation_style,
            language=create_data.language,
            outline=create_data.outline,
            template_id=create_data.template_id,
            custom_theme_id=create_data.custom_theme_id
        )
        
        # 保存到数据库
        self.db.add(base_document)
        self.db.add(presentation)
        await self.db.commit()
        await self.db.refresh(presentation)
        
        # 重新加载关联数据
        return await self.get_presentation_by_id(presentation_id)
    
    async def get_presentation_by_id(self, presentation_id: str) -> Optional[Presentation]:
        """根据ID获取演示文稿（包含基础文档信息）"""
        stmt = (
            select(Presentation)
            .options(
                selectinload(Presentation.base),
                selectinload(Presentation.custom_theme)
            )
            .where(Presentation.id == presentation_id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def update_presentation(
        self, 
        presentation_id: str, 
        update_data: PresentationUpdate
    ) -> Optional[Presentation]:
        """更新演示文稿"""
        # 分别处理基础文档和演示文稿的更新
        base_doc_updates = {}
        presentation_updates = {}
        
        # 提取基础文档更新字段
        if update_data.title is not None:
            base_doc_updates["title"] = update_data.title
        if update_data.thumbnail_url is not None:
            base_doc_updates["thumbnail_url"] = update_data.thumbnail_url
        if update_data.is_public is not None:
            base_doc_updates["is_public"] = update_data.is_public
        
        # 提取演示文稿更新字段
        presentation_fields = [
            "content", "theme", "image_model", "presentation_style", 
            "language", "outline", "template_id", "custom_theme_id"
        ]
        for field in presentation_fields:
            value = getattr(update_data, field, None)
            if value is not None:
                presentation_updates[field] = value
        
        # 更新基础文档
        if base_doc_updates:
            stmt = (
                update(BaseDocument)
                .where(BaseDocument.id == presentation_id)
                .values(**base_doc_updates)
            )
            await self.db.execute(stmt)
        
        # 更新演示文稿
        if presentation_updates:
            stmt = (
                update(Presentation)
                .where(Presentation.id == presentation_id)
                .values(**presentation_updates)
            )
            await self.db.execute(stmt)
        
        await self.db.commit()
        return await self.get_presentation_by_id(presentation_id)
    
    async def delete_presentation(self, presentation_id: str) -> bool:
        """删除演示文稿（级联删除基础文档）"""
        stmt = delete(BaseDocument).where(BaseDocument.id == presentation_id)
        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.rowcount > 0
    
    async def get_user_presentations(
        self, 
        user_id: str,
        skip: int = 0, 
        limit: int = 10,
        search: Optional[str] = None
    ) -> tuple[List[Presentation], int]:
        """获取用户的演示文稿列表"""
        # 构建查询条件
        stmt = (
            select(Presentation)
            .join(BaseDocument)
            .options(selectinload(Presentation.base))
            .where(
                and_(
                    BaseDocument.user_id == user_id,
                    BaseDocument.type == DocumentType.PRESENTATION
                )
            )
        )
        
        count_stmt = (
            select(count(Presentation.id))
            .join(BaseDocument)
            .where(
                and_(
                    BaseDocument.user_id == user_id,
                    BaseDocument.type == DocumentType.PRESENTATION
                )
            )
        )
        
        # 添加搜索条件
        if search:
            search_condition = BaseDocument.title.ilike(f"%{search}%")
            stmt = stmt.where(search_condition)
            count_stmt = count_stmt.where(search_condition)
        
        # 添加排序和分页
        stmt = stmt.order_by(BaseDocument.updated_at.desc()).offset(skip).limit(limit)
        
        # 执行查询
        result = await self.db.execute(stmt)
        presentations = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(presentations), total
    
    async def get_public_presentations(
        self,
        skip: int = 0, 
        limit: int = 10,
        search: Optional[str] = None
    ) -> tuple[List[Presentation], int]:
        """获取公开的演示文稿列表"""
        # 构建查询条件
        stmt = (
            select(Presentation)
            .join(BaseDocument)
            .options(selectinload(Presentation.base))
            .where(
                and_(
                    BaseDocument.is_public == True,
                    BaseDocument.type == DocumentType.PRESENTATION
                )
            )
        )
        
        count_stmt = (
            select(count(Presentation.id))
            .join(BaseDocument)
            .where(
                and_(
                    BaseDocument.is_public == True,
                    BaseDocument.type == DocumentType.PRESENTATION
                )
            )
        )
        
        # 添加搜索条件
        if search:
            search_condition = BaseDocument.title.ilike(f"%{search}%")
            stmt = stmt.where(search_condition)
            count_stmt = count_stmt.where(search_condition)
        
        # 添加排序和分页
        stmt = stmt.order_by(BaseDocument.updated_at.desc()).offset(skip).limit(limit)
        
        # 执行查询
        result = await self.db.execute(stmt)
        presentations = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(presentations), total
    
    async def get_user_presentation_count(self, user_id: str) -> int:
        """获取用户演示文稿总数"""
        stmt = (
            select(count(Presentation.id))
            .join(BaseDocument)
            .where(
                and_(
                    BaseDocument.user_id == user_id,
                    BaseDocument.type == DocumentType.PRESENTATION
                )
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar() or 0
