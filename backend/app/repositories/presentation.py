"""
演示文稿数据访问层
完全向前端Prisma模型看齐
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, desc, func

from app.models.presentation import BaseDocument, Presentation, CustomTheme, FavoriteDocument, GeneratedImage, DocumentType
from app.models.user import User
from app.utils.cuid import generate_cuid


class PresentationRepository:
    """演示文稿仓库"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ===== BaseDocument相关操作 =====
    
    def create_base_document(
        self,
        title: str,
        user_id: UUID,
        document_type: DocumentType = DocumentType.PRESENTATION,
        thumbnail_url: Optional[str] = None,
        is_public: bool = False
    ) -> BaseDocument:
        """创建基础文档"""
        doc_id = generate_cuid()
        
        base_doc = BaseDocument(
            id=doc_id,
            title=title,
            type=document_type,
            user_id=user_id,
            thumbnail_url=thumbnail_url,
            is_public=is_public,
            document_type=document_type.value.lower()
        )
        
        self.db.add(base_doc)
        self.db.flush()
        return base_doc
    
    def get_base_document_by_id(self, doc_id: str) -> Optional[BaseDocument]:
        """根据ID获取基础文档"""
        return self.db.query(BaseDocument).filter(BaseDocument.id == doc_id).first()
    
    def update_base_document(
        self,
        doc_id: str,
        title: Optional[str] = None,
        thumbnail_url: Optional[str] = None,
        is_public: Optional[bool] = None
    ) -> Optional[BaseDocument]:
        """更新基础文档"""
        base_doc = self.get_base_document_by_id(doc_id)
        if not base_doc:
            return None
        
        if title is not None:
            base_doc.title = title
        if thumbnail_url is not None:
            base_doc.thumbnail_url = thumbnail_url
        if is_public is not None:
            base_doc.is_public = is_public
            
        self.db.flush()
        return base_doc
    
    def delete_base_document(self, doc_id: str) -> bool:
        """删除基础文档（级联删除演示文稿）"""
        base_doc = self.get_base_document_by_id(doc_id)
        if not base_doc:
            return False
        
        self.db.delete(base_doc)
        self.db.flush()
        return True
    
    # ===== Presentation相关操作 =====
    
    def create_presentation(
        self,
        base_document: BaseDocument,
        content: Dict[str, Any],
        theme: str = "default",
        language: str = "zh-CN",
        image_model: Optional[str] = None,
        presentation_style: Optional[str] = None,
        outline: Optional[List[str]] = None,
        template_id: Optional[str] = None,
        custom_theme_id: Optional[str] = None
    ) -> Presentation:
        """创建演示文稿"""
        presentation = Presentation(
            id=base_document.id,
            content=content,
            theme=theme,
            language=language,
            image_model=image_model,
            presentation_style=presentation_style,
            outline=outline,
            template_id=template_id,
            custom_theme_id=custom_theme_id
        )
        
        self.db.add(presentation)
        self.db.flush()
        return presentation
    
    def get_presentation_by_id(self, presentation_id: str) -> Optional[Presentation]:
        """根据ID获取演示文稿"""
        return (
            self.db.query(Presentation)
            .options(joinedload(Presentation.base))
            .filter(Presentation.id == presentation_id)
            .first()
        )
    
    def update_presentation(
        self,
        presentation_id: str,
        content: Optional[Dict[str, Any]] = None,
        theme: Optional[str] = None,
        language: Optional[str] = None,
        image_model: Optional[str] = None,
        presentation_style: Optional[str] = None,
        outline: Optional[List[str]] = None,
        template_id: Optional[str] = None,
        custom_theme_id: Optional[str] = None
    ) -> Optional[Presentation]:
        """更新演示文稿"""
        presentation = self.get_presentation_by_id(presentation_id)
        if not presentation:
            return None
        
        if content is not None:
            presentation.content = content
        if theme is not None:
            presentation.theme = theme
        if language is not None:
            presentation.language = language
        if image_model is not None:
            presentation.image_model = image_model
        if presentation_style is not None:
            presentation.presentation_style = presentation_style
        if outline is not None:
            presentation.outline = outline
        if template_id is not None:
            presentation.template_id = template_id
        if custom_theme_id is not None:
            presentation.custom_theme_id = custom_theme_id
            
        self.db.flush()
        return presentation
    
    def get_presentation_with_base(self, presentation_id: str) -> Optional[Presentation]:
        """获取包含基础文档信息的演示文稿"""
        return (
            self.db.query(Presentation)
            .join(BaseDocument)
            .options(joinedload(Presentation.base))
            .filter(Presentation.id == presentation_id)
            .first()
        )
    
    # ===== 列表查询相关操作 =====
    
    def get_user_presentations(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 10,
        search: Optional[str] = None
    ) -> tuple[List[Presentation], int]:
        """获取用户的演示文稿列表"""
        query = (
            self.db.query(Presentation)
            .join(BaseDocument)
            .filter(BaseDocument.user_id == user_id)
            .filter(BaseDocument.type == DocumentType.PRESENTATION)
        )
        
        if search:
            query = query.filter(BaseDocument.title.ilike(f"%{search}%"))
        
        total = query.count()
        
        presentations = (
            query.options(joinedload(Presentation.base))
            .order_by(desc(BaseDocument.updated_at))
            .offset(skip)
            .limit(limit)
            .all()
        )
        
        return presentations, total
    
    def get_public_presentations(
        self,
        skip: int = 0,
        limit: int = 10,
        search: Optional[str] = None
    ) -> tuple[List[Presentation], int]:
        """获取公开的演示文稿列表"""
        query = (
            self.db.query(Presentation)
            .join(BaseDocument)
            .filter(BaseDocument.is_public == True)
            .filter(BaseDocument.type == DocumentType.PRESENTATION)
        )
        
        if search:
            query = query.filter(BaseDocument.title.ilike(f"%{search}%"))
        
        total = query.count()
        
        presentations = (
            query.options(joinedload(Presentation.base))
            .order_by(desc(BaseDocument.updated_at))
            .offset(skip)
            .limit(limit)
            .all()
        )
        
        return presentations, total
    
    # ===== CustomTheme相关操作 =====
    
    def create_custom_theme(
        self,
        name: str,
        user_id: UUID,
        theme_data: Dict[str, Any],
        description: Optional[str] = None,
        logo_url: Optional[str] = None,
        is_public: bool = False
    ) -> CustomTheme:
        """创建自定义主题"""
        theme_id = generate_cuid()
        
        theme = CustomTheme(
            id=theme_id,
            name=name,
            user_id=user_id,
            theme_data=theme_data,
            description=description,
            logo_url=logo_url,
            is_public=is_public
        )
        
        self.db.add(theme)
        self.db.flush()
        return theme
    
    def get_custom_theme_by_id(self, theme_id: str) -> Optional[CustomTheme]:
        """根据ID获取自定义主题"""
        return self.db.query(CustomTheme).filter(CustomTheme.id == theme_id).first()
    
    def get_user_custom_themes(self, user_id: UUID) -> List[CustomTheme]:
        """获取用户的自定义主题列表"""
        return (
            self.db.query(CustomTheme)
            .filter(CustomTheme.user_id == user_id)
            .order_by(desc(CustomTheme.created_at))
            .all()
        )
    
    def get_public_custom_themes(self) -> List[CustomTheme]:
        """获取公开的自定义主题列表"""
        return (
            self.db.query(CustomTheme)
            .filter(CustomTheme.is_public == True)
            .order_by(desc(CustomTheme.created_at))
            .all()
        )
    
    # ===== FavoriteDocument相关操作 =====
    
    def add_favorite_document(self, user_id: UUID, document_id: str) -> Optional[FavoriteDocument]:
        """添加收藏文档"""
        # 检查是否已收藏
        existing = (
            self.db.query(FavoriteDocument)
            .filter(
                and_(
                    FavoriteDocument.user_id == user_id,
                    FavoriteDocument.document_id == document_id
                )
            )
            .first()
        )
        
        if existing:
            return existing
        
        # 检查文档是否存在
        doc = self.get_base_document_by_id(document_id)
        if not doc:
            return None
        
        favorite = FavoriteDocument(
            user_id=user_id,
            document_id=document_id
        )
        
        self.db.add(favorite)
        self.db.flush()
        return favorite
    
    def remove_favorite_document(self, user_id: UUID, document_id: str) -> bool:
        """移除收藏文档"""
        favorite = (
            self.db.query(FavoriteDocument)
            .filter(
                and_(
                    FavoriteDocument.user_id == user_id,
                    FavoriteDocument.document_id == document_id
                )
            )
            .first()
        )
        
        if not favorite:
            return False
        
        self.db.delete(favorite)
        self.db.flush()
        return True
    
    def get_user_favorites(self, user_id: UUID) -> List[FavoriteDocument]:
        """获取用户的收藏列表"""
        return (
            self.db.query(FavoriteDocument)
            .options(joinedload(FavoriteDocument.document))
            .filter(FavoriteDocument.user_id == user_id)
            .order_by(desc(FavoriteDocument.created_at))
            .all()
        )
    
    # ===== GeneratedImage相关操作 =====
    
    def create_generated_image(
        self,
        user_id: UUID,
        url: str,
        prompt: str
    ) -> GeneratedImage:
        """创建生成图片记录"""
        image_id = generate_cuid()
        
        image = GeneratedImage(
            id=image_id,
            user_id=user_id,
            url=url,
            prompt=prompt
        )
        
        self.db.add(image)
        self.db.flush()
        return image
    
    def get_user_generated_images(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 10
    ) -> tuple[List[GeneratedImage], int]:
        """获取用户生成的图片列表"""
        query = self.db.query(GeneratedImage).filter(GeneratedImage.user_id == user_id)
        
        total = query.count()
        
        images = (
            query.order_by(desc(GeneratedImage.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )
        
        return images, total
    
    def get_generated_image_by_id(self, image_id: str) -> Optional[GeneratedImage]:
        """根据ID获取生成图片"""
        return self.db.query(GeneratedImage).filter(GeneratedImage.id == image_id).first()
    
    # ===== 统计相关操作 =====
    
    def get_user_document_count(self, user_id: UUID) -> Dict[str, int]:
        """获取用户文档统计"""
        counts = (
            self.db.query(BaseDocument.type, func.count(BaseDocument.id))
            .filter(BaseDocument.user_id == user_id)
            .group_by(BaseDocument.type)
            .all()
        )
        
        result = {}
        for doc_type, count in counts:
            result[doc_type.value] = count
            
        return result
    
    def commit(self):
        """提交事务"""
        self.db.commit()
    
    def rollback(self):
        """回滚事务"""
        self.db.rollback()
