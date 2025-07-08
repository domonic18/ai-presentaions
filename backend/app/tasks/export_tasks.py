"""
PPTX导出相关的异步任务
"""
import os
import tempfile
from typing import Dict, Any
from pathlib import Path

from celery import current_task
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.celery_app import celery_app
from app.core.config import settings
from app.core.logging import get_logger
from app.models.presentation import Presentation
from app.models.document import BaseDocument
from app.services.export.pptx_exporter import PptxExporter

logger = get_logger(__name__)

# 创建数据库会话工厂（同步版本，用于Celery任务）
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@celery_app.task(bind=True, name="export_presentation_to_pptx")
def export_presentation_to_pptx(
    self,
    presentation_id: str,
    user_id: str,
    export_options: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    导出演示文稿为PPTX文件
    
    Args:
        presentation_id: 演示文稿ID
        user_id: 用户ID
        export_options: 导出选项
        
    Returns:
        包含文件路径和下载URL的字典
    """
    try:
        # 更新任务状态为开始处理
        current_task.update_state(
            state="PROGRESS",
            meta={"step": "开始导出", "progress": 10}
        )
        
        # 获取演示文稿数据
        db = SessionLocal()
        try:
            # 通过base_documents表的关联查询演示文稿
            presentation = db.query(Presentation).join(BaseDocument).filter(
                Presentation.id == presentation_id,
                BaseDocument.user_id == user_id
            ).first()
            
            if not presentation:
                raise ValueError(f"演示文稿不存在或无权限访问: {presentation_id}")
            
            logger.info(
                message="开始导出PPTX",
                extra_data={
                    "presentation_id": presentation_id,
                    "title": presentation.base.title if presentation.base else "未知标题",
                    "user_id": user_id
                }
            )
            
            # 更新任务状态
            current_task.update_state(
                state="PROGRESS",
                meta={"step": "解析演示文稿内容", "progress": 30}
            )
            
            # 创建PPTX导出器
            exporter = PptxExporter()
            
            # 更新任务状态
            current_task.update_state(
                state="PROGRESS",
                meta={"step": "生成PPTX文件", "progress": 50}
            )
            
            # 生成PPTX文件
            # 使用主题配置服务构建完整的theme配置
            from app.services.theme_config_service import theme_config_service
            
            # 从主题配置服务获取正确的主题配置
            theme_config = theme_config_service.convert_theme_for_export(
                theme_name=presentation.theme,
                presentation_style=presentation.presentation_style,
                mode="light"  # 默认使用light模式，可以根据需要调整
            )
            
            # 合并演示文稿的其他信息
            theme_config.update({
                "theme": presentation.theme,
                "image_model": presentation.image_model,
                "presentation_style": presentation.presentation_style,
                "language": presentation.language,
                # 用户自定义的导出选项（可以覆盖默认值）
                **(export_options or {})
            })
            
            file_path = exporter.export_presentation(
                presentation=presentation,
                theme_config=theme_config
            )
            
            # 更新任务状态
            current_task.update_state(
                state="PROGRESS",
                meta={"step": "准备下载链接", "progress": 90}
            )
            
            # 确保文件在正确的exports目录中
            export_dir = Path(settings.export_dir)
            export_dir.mkdir(parents=True, exist_ok=True)
            
            file_name = os.path.basename(file_path)
            final_file_path = export_dir / file_name
            
            # 如果文件不在正确的exports目录，移动它
            if not str(file_path).startswith(str(export_dir)):
                import shutil
                shutil.move(file_path, final_file_path)
                file_path = str(final_file_path)
            
            # 生成文件ID（基于presentation_id，便于后续查找和权限验证）
            file_id = presentation_id
            
            logger.info(
                message="PPTX导出完成",
                extra_data={
                    "presentation_id": presentation_id,
                    "file_path": file_path,
                    "file_size": os.path.getsize(file_path),
                    "file_id": file_id
                }
            )
            
            return {
                "status": "success",
                "file_path": file_path,
                "file_id": file_id,
                "file_name": file_name,
                "file_size": os.path.getsize(file_path),
                "presentation_title": presentation.base.title if presentation.base else "未知标题"
            }
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(
            message="PPTX导出失败",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "user_id": user_id
            }
        )
        
        # 更新任务状态为失败，使用正确的异常信息格式
        current_task.update_state(
            state="FAILURE",
            meta={
                "error": str(e),
                "step": "导出失败",
                "exc_type": type(e).__name__,
                "exc_message": str(e)
            }
        )
        
        # 重新抛出异常，但确保Celery能正确处理
        raise type(e)(str(e))


@celery_app.task(name="cleanup_export_files")
def cleanup_export_files(file_path: str) -> None:
    """
    清理导出的文件
    
    Args:
        file_path: 要清理的文件路径
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"已清理导出文件: {file_path}")
    except Exception as e:
        logger.error(f"清理导出文件失败: {file_path}, 错误: {e}") 