"""
图片数据访问层
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, desc, update
from sqlalchemy.sql.functions import count

from app.models.image import Image
from app.schemas.image import ImageCreate
from app.utils.cuid import generate_cuid
from .base import BaseRepository


class ImageRepository(BaseRepository):
    """图片Repository"""
    
    @property
    def model(self):
        return Image
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    async def create_image(
        self, 
        create_data: ImageCreate, 
        user_id: str
    ) -> Image:
        """创建生成图片记录"""
        
        db_image = Image(
            id=generate_cuid(),
            user_id=user_id,
            prompt=create_data.prompt,
            image_url=create_data.image_url,
            access_url=getattr(create_data, 'access_url', None),
            model_name=create_data.model_name,
            width=create_data.width,
            height=create_data.height,
            file_size=create_data.file_size,
            mime_type=create_data.mime_type,
            file_hash=create_data.file_hash,
            cos_key=create_data.cos_key,
            cos_bucket=create_data.cos_bucket,
            cos_region=create_data.cos_region,
            source_type=getattr(create_data, 'source_type', 'generated'),
            original_filename=getattr(create_data, 'original_filename', None),
            description=getattr(create_data, 'description', None),
            tags=getattr(create_data, 'tags', None),
            is_public=getattr(create_data, 'is_public', False),
            storage_status=getattr(create_data, 'storage_status', 'active')
        )
        
        self.db.add(db_image)
        await self.db.commit()
        await self.db.refresh(db_image)
        return db_image
    
    async def get_image_by_id(self, image_id: str) -> Optional[Image]:
        """根据ID获取图片"""
        stmt = select(Image).where(Image.id == image_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_image_by_hash(self, file_hash: str, user_id: str) -> Optional[Image]:
        """根据文件哈希获取图片"""
        stmt = select(Image).where(
            Image.file_hash == file_hash,
            Image.user_id == user_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def update_image(self, image_id: str, update_data: Dict[str, Any]) -> Optional[Image]:
        """更新图片记录"""
        stmt = (
            update(Image)
            .where(Image.id == image_id)
            .values(**update_data)
        )
        
        result = await self.db.execute(stmt)
        await self.db.commit()
        
        if result.rowcount > 0:
            # 返回更新后的记录
            return await self.get_image_by_id(image_id)
        return None
    
    async def delete_image(self, image_id: str) -> bool:
        """删除图片记录"""
        stmt = delete(Image).where(Image.id == image_id)
        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.rowcount > 0
    
    async def get_user_images(
        self, 
        user_id: str,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[Image], int]:
        """获取用户的图片列表"""
        # 构建查询条件
        stmt = (
            select(Image)
            .where(Image.user_id == user_id)
            .order_by(desc(Image.created_at))
            .offset(skip)
            .limit(limit)
        )
        
        count_stmt = select(count(Image.id)).where(Image.user_id == user_id)
        
        # 执行查询
        result = await self.db.execute(stmt)
        images = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(images), total
    
    async def get_user_image_count(self, user_id: str) -> int:
        """获取用户图片总数"""
        stmt = select(count(Image.id)).where(Image.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar() or 0
    
    async def get_images_by_model(
        self, 
        model_name: str,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[Image], int]:
        """根据模型名称获取图片列表"""
        # 构建查询条件
        stmt = (
            select(Image)
            .where(Image.model_name == model_name)
            .order_by(desc(Image.created_at))
            .offset(skip)
            .limit(limit)
        )
        
        count_stmt = select(count(Image.id)).where(Image.model_name == model_name)
        
        # 执行查询
        result = await self.db.execute(stmt)
        images = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(images), total
    
    async def get_by_prompt_hash(
        self, 
        prompt_hash: str,
        user_id: Optional[str] = None,
        limit: int = 10
    ) -> List[Image]:
        """
        根据提示词哈希获取图片
        
        Args:
            prompt_hash: 提示词哈希值
            user_id: 用户ID（可选，用于用户隔离）
            limit: 返回数量限制
            
        Returns:
            图片列表
        """
        stmt = select(Image).where(Image.prompt_hash == prompt_hash)
        
        # 如果指定了用户ID，添加用户过滤
        if user_id:
            stmt = stmt.where(Image.user_id == user_id)
        
        # 按创建时间排序，限制数量
        stmt = stmt.order_by(desc(Image.created_at)).limit(limit)
        
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
    
    async def get_cos_stored_images(
        self, 
        user_id: Optional[str] = None,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[Image], int]:
        """
        获取COS存储的图片列表
        
        Args:
            user_id: 用户ID（可选）
            skip: 跳过数量
            limit: 返回数量限制
            
        Returns:
            (图片列表, 总数)
        """
        # 构建查询条件：有COS信息的图片
        stmt = (
            select(Image)
            .where(Image.cos_key.isnot(None))
            .where(Image.cos_bucket.isnot(None))
            .where(Image.cos_region.isnot(None))
        )
        
        # 如果指定了用户ID，添加用户过滤
        if user_id:
            stmt = stmt.where(Image.user_id == user_id)
        
        # 按创建时间排序
        stmt = stmt.order_by(desc(Image.created_at)).offset(skip).limit(limit)
        
        # 执行查询
        result = await self.db.execute(stmt)
        images = result.scalars().all()
        
        # 构建计数查询
        count_stmt = (
            select(count(Image.id))
            .where(Image.cos_key.isnot(None))
            .where(Image.cos_bucket.isnot(None))
            .where(Image.cos_region.isnot(None))
        )
        
        if user_id:
            count_stmt = count_stmt.where(Image.user_id == user_id)
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(images), total
    
    async def get_hybrid_stored_images(
        self, 
        user_id: Optional[str] = None,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[Image], int]:
        """
        获取混合存储的图片列表（既有COS又有本地存储）
        
        Args:
            user_id: 用户ID（可选）
            skip: 跳过数量
            limit: 返回数量限制
            
        Returns:
            (图片列表, 总数)
        """
        # 在当前模型中，没有混合存储的概念，返回空列表
        return [], 0
    
    async def update_cos_info(
        self, 
        image_id: str, 
        cos_key: str, 
        cos_bucket: str, 
        cos_region: str,
        prompt_hash: Optional[str] = None
    ) -> Optional[Image]:
        """
        更新图片的COS信息
        
        Args:
            image_id: 图片ID
            cos_key: COS对象键
            cos_bucket: COS存储桶
            cos_region: COS地域
            prompt_hash: 提示词哈希（可选）
            
        Returns:
            更新后的图片记录
        """
        update_data = {
            'cos_key': cos_key,
            'cos_bucket': cos_bucket,
            'cos_region': cos_region
        }
        
        # 如果提供了prompt_hash，也更新
        if prompt_hash:
            update_data['prompt_hash'] = prompt_hash
        
        return await self.update_image(image_id, update_data)
    
    async def get_storage_stats(self) -> Dict[str, Any]:
        """
        获取存储统计信息
        
        Returns:
            统计信息字典
        """
        # 总图片数
        total_stmt = select(count(Image.id))
        total_result = await self.db.execute(total_stmt)
        total_images = total_result.scalar() or 0
        
        # COS存储的图片数
        cos_stmt = select(count(Image.id)).where(Image.cos_key.isnot(None))
        cos_result = await self.db.execute(cos_stmt)
        cos_images_count = cos_result.scalar() or 0
        
        # 本地存储的图片数（当前模型不支持本地存储）
        local_images_count = 0
        
        # 混合存储的图片数（当前模型不支持混合存储）
        hybrid_images_count = 0
        
        # 按模型统计
        model_stmt = select(
            Image.model_name,
            count(Image.id)
        ).group_by(Image.model_name)
        
        model_result = await self.db.execute(model_stmt)
        model_stats = dict(model_result.all())
        
        return {
            'total_images': total_images,
            'cos_images_count': cos_images_count,
            'local_images_count': local_images_count,
            'hybrid_images_count': hybrid_images_count,
            'url_only_images_count': total_images - cos_images_count,
            'model_stats': model_stats
        }
    
    async def count_user_images(self, user_id: str) -> int:
        """统计用户的图片总数"""
        stmt = select(count(Image.id)).where(Image.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar() or 0
    
    async def count_cos_stored_images(self, user_id: str) -> int:
        """统计用户COS存储的图片数量"""
        stmt = (
            select(count(Image.id))
            .where(Image.user_id == user_id)
            .where(Image.cos_key.isnot(None))
        )
        result = await self.db.execute(stmt)
        return result.scalar() or 0
    
    async def count_local_stored_images(self, user_id: str) -> int:
        """统计用户本地存储的图片数量"""
        # 在当前模型中，没有本地存储的概念，返回0
        return 0
    
    async def count_user_images_with_prompt_hash(self, user_id: str) -> int:
        """统计用户有prompt_hash的图片数量"""
        stmt = (
            select(count(Image.id))
            .where(Image.user_id == user_id)
            .where(Image.prompt_hash.isnot(None))
        )
        result = await self.db.execute(stmt)
        return result.scalar() or 0
    
    async def count_user_images_with_prompt(self, user_id: str) -> int:
        """统计用户有提示词的图片数量"""
        stmt = (
            select(count(Image.id))
            .where(Image.user_id == user_id)
            .where(Image.prompt.isnot(None))
            .where(Image.prompt != "")  # 排除空字符串
        )
        result = await self.db.execute(stmt)
        return result.scalar() or 0
    
    async def get_all_images(
        self, 
        skip: int = 0, 
        limit: int = 1000
    ) -> List[Image]:
        """获取所有图片（用于全局搜索，需要分页）"""
        stmt = (
            select(Image)
            .order_by(desc(Image.created_at))
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
    
    async def search_by_prompt_similarity(
        self, 
        prompt: str, 
        user_id: Optional[str] = None,
        similarity_threshold: float = 0.7,
        limit: int = 10
    ) -> List[Image]:
        """
        根据提示词相似度搜索图片
        
        Args:
            prompt: 搜索提示词
            user_id: 用户ID（可选）
            similarity_threshold: 相似度阈值
            limit: 返回数量限制
            
        Returns:
            相似图片列表
        """
        # 这里可以实现更复杂的文本相似度搜索
        # 暂时使用简单的包含关系搜索
        stmt = select(Image).where(
            Image.prompt.ilike(f"%{prompt}%")
        )
        
        if user_id:
            stmt = stmt.where(Image.user_id == user_id)
        
        stmt = stmt.order_by(desc(Image.created_at)).limit(limit)
        
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
    
    async def get_user_upload_statistics(self, user_id: str) -> Dict[str, Any]:
        """获取用户上传统计信息"""
        from sqlalchemy.sql.functions import func, max as sql_max
        
        # 统计上传图片数量和总大小
        stats_stmt = select(
            count(Image.id).label('total_count'),
            func.coalesce(func.sum(Image.file_size), 0).label('total_size'),
            sql_max(Image.created_at).label('last_upload')
        ).where(
            Image.user_id == user_id,
            Image.source_type == 'uploaded'
        )
        
        stats_result = await self.db.execute(stats_stmt)
        stats = stats_result.first()
        
        # 统计文件类型分布
        types_stmt = select(
            Image.mime_type,
            count(Image.id).label('count')
        ).where(
            Image.user_id == user_id,
            Image.source_type == 'uploaded'
        ).group_by(Image.mime_type)
        
        types_result = await self.db.execute(types_stmt)
        file_types = {row.mime_type: row.count for row in types_result.all()}
        
        return {
            'total_count': stats.total_count if stats else 0,
            'total_size': stats.total_size if stats else 0,
            'last_upload': stats.last_upload if stats else None,
            'file_types': file_types
        }