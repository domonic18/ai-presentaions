"""
模型处理器 - 处理AI模型相关的请求处理、日志记录和错误处理
采用薄路由、重服务的架构设计
"""

from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.models.model_service import ModelService
from app.utils.error_handler import ErrorHandler
from app.utils.logger_helper import LoggerHelper


class ModelHandler:
    """模型处理器 - 处理AI模型相关的请求处理、日志记录和错误处理"""
    
    def __init__(self):
        """初始化处理器"""
        self.model_service = ModelService()
    
    async def handle_get_available_models(
        self,
        model_type: Optional[str] = None,
        user_id: Optional[str] = None,
        request: Optional[Request] = None
    ) -> Dict[str, Any]:
        """
        处理获取可用模型列表请求
        
        Args:
            model_type: 模型类型 (text, image, embedding)
            user_id: 用户ID
            request: FastAPI请求对象
            
        Returns:
            Dict[str, Any]: 可用模型列表
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="获取可用模型",
                user_id=user_id,
                request=request,
                extra_data={"model_type": model_type}
            )
            
            # 调用服务层获取模型
            models = await self.model_service.get_available_models(
                model_type=model_type,
                current_user_id=user_id
            )
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="获取可用模型",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={
                    "model_type": model_type,
                    "models_count": len(models.get('models', []))
                }
            )
            
            return models
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="获取可用模型",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"model_type": model_type}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取可用模型",
                user_id=user_id,
                extra_data={"model_type": model_type},
                start_time=start_time
            )
    
    async def handle_get_default_models(
        self,
        user_id: Optional[str] = None,
        request: Optional[Request] = None
    ) -> Dict[str, Any]:
        """
        处理获取默认模型请求
        
        Args:
            user_id: 用户ID
            request: FastAPI请求对象
            
        Returns:
            Dict[str, Any]: 默认模型配置
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="获取默认模型",
                user_id=user_id,
                request=request
            )
            
            # 调用服务层获取默认模型
            default_models = await self.model_service.get_default_models()
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="获取默认模型",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"default_models_count": len(default_models)}
            )
            
            return default_models
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="获取默认模型",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取默认模型",
                user_id=user_id,
                start_time=start_time
            )
    
    async def handle_get_model_detail(
        self,
        model_id: str,
        user_id: Optional[str] = None,
        request: Optional[Request] = None
    ) -> Dict[str, Any]:
        """
        处理获取模型详情请求
        
        Args:
            model_id: 模型ID
            user_id: 用户ID
            request: FastAPI请求对象
            
        Returns:
            Dict[str, Any]: 模型详情
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="获取模型详情",
                user_id=user_id,
                request=request,
                extra_data={"model_id": model_id}
            )
            
            # 调用服务层获取模型详情
            model_detail = await self.model_service.get_model_detail(model_id)
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="获取模型详情",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"model_id": model_id}
            )
            
            return model_detail
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="获取模型详情",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"model_id": model_id}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取模型详情",
                user_id=user_id,
                extra_data={"model_id": model_id},
                start_time=start_time
            )