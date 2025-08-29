"""
图片服务实现类
基于BaseImageService接口的具体实现
"""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.exc import SQLAlchemyError

from app.models.image import Image
from app.schemas.image import (
    ImageCreate, ImageUpdate, ImageFilters, ImageResponse
)
from app.services.image.base_service import BaseImageService, ImageServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)


class ImageServiceImplementation(BaseImageService):
    """图片服务具体实现"""
    
    async def create_image(
        self, create_data: ImageCreate, user_id: str
    ) -> Image:
        """创建图片记录"""
        try:
            # 从create_data中提取字段创建Image实例
            image_data = {
                'user_id': user_id,
                'prompt': create_data.prompt,
                'image_url': create_data.image_url,
                'source_type': create_data.source_type,
                'model_name': create_data.model_name,
                'width': create_data.width,
                'height': create_data.height,
                'file_size': create_data.file_size,
                'mime_type': create_data.mime_type,
                'original_filename': create_data.original_filename,
                'description': create_data.description,
                'tags': create_data.tags,
                'is_public': create_data.is_public,
                'storage_status': create_data.storage_status,
                'cos_key': create_data.cos_key,
                'cos_bucket': create_data.cos_bucket,
                'cos_region': create_data.cos_region,
            }
            
            # 创建Image实例
            image = Image(**image_data)
            
            # 添加到数据库会话
            self.db.add(image)
            await self.db.commit()
            await self.db.refresh(image)
            
            logger.info(
                "图片创建成功",
                extra_data={
                    "image_id": image.id,
                    "source_type": image.source_type,
                    "user_id": user_id
                },
                operation="create_image"
            )
            
            return image
            
        except SQLAlchemyError as e:
            await self.db.rollback()
            logger.error(
                "创建图片数据库错误",
                extra_data={"error": str(e), "user_id": user_id},
                operation="create_image_db_error"
            )
            raise ImageServiceError(
                message="创建图片记录失败",
                code="DATABASE_ERROR",
                details={"error": str(e)}
            )
        except Exception as e:
            await self.db.rollback()
            logger.error(
                "创建图片未知错误",
                extra_data={"error": str(e), "user_id": user_id},
                operation="create_image_unknown_error"
            )
            raise ImageServiceError(
                message="创建图片记录时发生未知错误",
                code="UNKNOWN_ERROR",
                details={"error": str(e)}
            )

    async def get_image(self, image_id: str, user_id: str) -> Optional[Image]:
        """获取图片详情"""
        try:
            stmt = select(Image).where(
                Image.id == image_id,
                Image.user_id == user_id,
                Image.storage_status == 'active'
            )
            result = await self.db.execute(stmt)
            image = result.scalar_one_or_none()
            
            if image:
                logger.debug(
                    "获取图片成功",
                    extra_data={"image_id": image_id, "user_id": user_id},
                    operation="get_image"
                )
            else:
                logger.debug(
                    "图片不存在或无权限",
                    extra_data={"image_id": image_id, "user_id": user_id},
                    operation="get_image_not_found"
                )
            
            return image
            
        except SQLAlchemyError as e:
            logger.error(
                "获取图片数据库错误",
                extra_data={
                    "error": str(e), "image_id": image_id, "user_id": user_id
                },
                operation="get_image_db_error"
            )
            raise ImageServiceError(
                message="获取图片详情失败",
                code="DATABASE_ERROR",
                details={"error": str(e)}
            )

    async def list_images(
        self, 
        user_id: str, 
        filters: Optional[ImageFilters] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Image]:
        """获取图片列表"""
        try:
            # 构建基础查询
            stmt = select(Image).where(
                Image.user_id == user_id,
                Image.storage_status == 'active'
            )
            
            # 应用过滤器
            if filters:
                if filters.source_type:
                    stmt = stmt.where(Image.source_type == filters.source_type)
                if filters.model_name:
                    stmt = stmt.where(Image.model_name == filters.model_name)
                if filters.is_public is not None:
                    stmt = stmt.where(Image.is_public == filters.is_public)
                if filters.storage_status:
                    stmt = stmt.where(
                        Image.storage_status == filters.storage_status
                    )
            
            # 应用分页和排序
            stmt = stmt.order_by(
                Image.created_at.desc()
            ).offset(skip).limit(limit)
            
            result = await self.db.execute(stmt)
            images = result.scalars().all()
            
            logger.debug(
                "获取图片列表成功",
                extra_data={
                    "user_id": user_id,
                    "count": len(images),
                    "skip": skip,
                    "limit": limit
                },
                operation="list_images"
            )
            
            return images
            
        except SQLAlchemyError as e:
            logger.error(
                "获取图片列表数据库错误",
                extra_data={"error": str(e), "user_id": user_id},
                operation="list_images_db_error"
            )
            raise ImageServiceError(
                message="获取图片列表失败",
                code="DATABASE_ERROR",
                details={"error": str(e)}
            )

    async def update_image(
        self, 
        image_id: str, 
        user_id: str, 
        update_data: ImageUpdate
    ) -> Optional[Image]:
        """更新图片信息"""
        try:
            # 先检查图片是否存在且属于用户
            image = await self.get_image(image_id, user_id)
            if not image:
                return None
            
            # 构建更新字段
            update_fields = {}
            if update_data.description is not None:
                update_fields['description'] = update_data.description
            if update_data.tags is not None:
                update_fields['tags'] = update_data.tags
            if update_data.is_public is not None:
                update_fields['is_public'] = update_data.is_public
            if update_data.storage_status is not None:
                update_fields['storage_status'] = update_data.storage_status
            if update_data.original_filename is not None:
                update_fields['original_filename'] = update_data.original_filename
            
            if not update_fields:
                return image  # 没有需要更新的字段
            
            # 执行更新
            stmt = update(Image).where(
                Image.id == image_id,
                Image.user_id == user_id
            ).values(**update_fields)
            
            await self.db.execute(stmt)
            await self.db.commit()
            
            # 重新获取更新后的图片
            updated_image = await self.get_image(image_id, user_id)
            
            logger.info(
                "图片更新成功",
                extra_data={
                    "image_id": image_id,
                    "user_id": user_id,
                    "updated_fields": list(update_fields.keys())
                },
                operation="update_image"
            )
            
            return updated_image
            
        except SQLAlchemyError as e:
            await self.db.rollback()
            logger.error(
                "更新图片数据库错误",
                extra_data={
                    "error": str(e), "image_id": image_id, "user_id": user_id
                },
                operation="update_image_db_error"
            )
            raise ImageServiceError(
                message="更新图片信息失败",
                code="DATABASE_ERROR",
                details={"error": str(e)}
            )

    async def delete_image(self, image_id: str, user_id: str) -> bool:
        """删除图片（软删除）"""
        try:
            # 先检查图片是否存在且属于用户
            image = await self.get_image(image_id, user_id)
            if not image:
                return False
            
            # 执行软删除（更新storage_status为deleted）
            stmt = update(Image).where(
                Image.id == image_id,
                Image.user_id == user_id
            ).values(storage_status='deleted')
            
            result = await self.db.execute(stmt)
            await self.db.commit()
            
            deleted = result.rowcount > 0
            
            if deleted:
                logger.info(
                    "图片删除成功",
                    extra_data={"image_id": image_id, "user_id": user_id},
                    operation="delete_image"
                )
            else:
                logger.warning(
                    "图片删除失败",
                    extra_data={"image_id": image_id, "user_id": user_id},
                    operation="delete_image_failed"
                )
            
            return deleted
            
        except SQLAlchemyError as e:
            await self.db.rollback()
            logger.error(
                "删除图片数据库错误",
                extra_data={"error": str(e), "image_id": image_id, "user_id": user_id},
                operation="delete_image_db_error"
            )
            raise ImageServiceError(
                message="删除图片失败",
                code="DATABASE_ERROR",
                details={"error": str(e)}
            )

    async def get_image_url(
        self, 
        image_id: str, 
        user_id: str, 
        expires: int = 3600
    ) -> Optional[str]:
        """获取图片访问URL"""
        try:
            image = await self.get_image(image_id, user_id)
            if not image:
                return None
            
            # 如果图片存储在COS，生成预签名URL
            if image.cos_key:
                from app.services.image.storage.cos_storage import COSStorage
                cos_storage = COSStorage()
                return cos_storage.generate_presigned_url(
                    image.cos_key, expires=expires
                )
            
            # 否则返回原始URL
            return image.image_url
            
        except Exception as e:
            logger.error(
                "获取图片URL失败",
                extra_data={"error": str(e), "image_id": image_id, "user_id": user_id},
                operation="get_image_url_error"
            )
            raise ImageServiceError(
                message="获取图片访问URL失败",
                code="URL_GENERATION_ERROR",
                details={"error": str(e)}
            )

    async def count_images(
        self, 
        user_id: str, 
        filters: Optional[ImageFilters] = None
    ) -> int:
        """统计图片数量"""
        try:
            # 构建基础查询
            stmt = select(Image).where(
                Image.user_id == user_id,
                Image.storage_status == 'active'
            )
            
            # 应用过滤器
            if filters:
                if filters.source_type:
                    stmt = stmt.where(Image.source_type == filters.source_type)
                if filters.model_name:
                    stmt = stmt.where(Image.model_name == filters.model_name)
                if filters.is_public is not None:
                    stmt = stmt.where(Image.is_public == filters.is_public)
                if filters.storage_status:
                    stmt = stmt.where(
                        Image.storage_status == filters.storage_status
                    )
            
            result = await self.db.execute(stmt)
            count = len(result.scalars().all())
            
            logger.debug(
                "统计图片数量成功",
                extra_data={"user_id": user_id, "count": count},
                operation="count_images"
            )
            
            return count
            
        except SQLAlchemyError as e:
            logger.error(
                "统计图片数量数据库错误",
                extra_data={"error": str(e), "user_id": user_id},
                operation="count_images_db_error"
            )
            raise ImageServiceError(
                message="统计图片数量失败",
                code="DATABASE_ERROR",
                details={"error": str(e)}
            )