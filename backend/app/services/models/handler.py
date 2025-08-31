"""
模型处理器 - 处理AI模型相关的请求处理、日志记录和错误处理
采用薄路由、重服务的架构设计
"""

from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.models.service import ModelService
from app.services.models.test_service import ModelTestService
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
            default_models = await self.model_service.get_default_models(current_user_id=user_id)
            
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
    
    # ===== Admin 管理接口处理 =====
    
    async def handle_list_models(
        self,
        model_type: Optional[str] = None,
        user_id: Optional[str] = None,
        request: Optional[Request] = None,
        db: Optional[AsyncSession] = None
    ) -> list:
        """
        处理获取模型列表请求（管理员）
        
        Args:
            model_type: 模型类型过滤
            user_id: 用户ID
            request: FastAPI请求对象
            db: 数据库会话
            
        Returns:
            list: 模型列表
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="管理员获取模型列表",
                user_id=user_id,
                request=request,
                extra_data={"model_type": model_type}
            )
            
            # 调用服务层获取模型列表
            models = await self.model_service.list_models(db, model_type)
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="管理员获取模型列表",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={
                    "model_type": model_type,
                    "models_count": len(models)
                }
            )
            
            return models
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="管理员获取模型列表",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"model_type": model_type}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="管理员获取模型列表",
                user_id=user_id,
                extra_data={"model_type": model_type},
                start_time=start_time
            )

    async def handle_create_model(
        self,
        payload: Any,
        user_id: Optional[str] = None,
        request: Optional[Request] = None,
        db: Optional[AsyncSession] = None
    ) -> Any:
        """
        处理创建模型请求（管理员）
        
        Args:
            payload: 创建数据
            user_id: 用户ID
            request: FastAPI请求对象
            db: 数据库会话
            
        Returns:
            Any: 创建的模型
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="管理员创建模型",
                user_id=user_id,
                request=request,
                extra_data={"model_name": getattr(payload, 'name', 'Unknown')}
            )
            
            # 调用服务层创建模型
            created_model = await self.model_service.create_model(db, payload)
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="管理员创建模型",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={
                    "model_id": getattr(created_model, 'id', 'Unknown'),
                    "model_name": getattr(created_model, 'name', 'Unknown')
                }
            )
            
            return created_model
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="管理员创建模型",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"model_name": getattr(payload, 'name', 'Unknown')}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="管理员创建模型",
                user_id=user_id,
                extra_data={"model_name": getattr(payload, 'name', 'Unknown')},
                start_time=start_time
            )

    async def handle_get_model_by_name(
        self,
        model_name: str,
        user_id: Optional[str] = None,
        request: Optional[Request] = None,
        db: Optional[AsyncSession] = None
    ) -> Any:
        """
        处理获取模型详情请求（管理员）
        
        Args:
            model_name: 模型名称
            user_id: 用户ID
            request: FastAPI请求对象
            db: 数据库会话
            
        Returns:
            Any: 模型详情
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="管理员获取模型详情",
                user_id=user_id,
                request=request,
                extra_data={"model_name": model_name}
            )
            
            # 调用服务层获取模型
            model = await self.model_service.get_model_by_name(db, model_name)
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="管理员获取模型详情",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"model_name": model_name}
            )
            
            return model
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="管理员获取模型详情",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"model_name": model_name}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="管理员获取模型详情",
                user_id=user_id,
                extra_data={"model_name": model_name},
                start_time=start_time
            )

    async def handle_update_model(
        self,
        model_name: str,
        payload: Any,
        user_id: Optional[str] = None,
        request: Optional[Request] = None,
        db: Optional[AsyncSession] = None
    ) -> Any:
        """
        处理更新模型请求（管理员）
        
        Args:
            model_name: 模型名称
            payload: 更新数据
            user_id: 用户ID
            request: FastAPI请求对象
            db: 数据库会话
            
        Returns:
            Any: 更新的模型
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="管理员更新模型",
                user_id=user_id,
                request=request,
                extra_data={"model_name": model_name}
            )
            
            # 调用服务层更新模型
            updated_model = await self.model_service.update_model(db, model_name, payload)
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="管理员更新模型",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"model_name": model_name}
            )
            
            return updated_model
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="管理员更新模型",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"model_name": model_name}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="管理员更新模型",
                user_id=user_id,
                extra_data={"model_name": model_name},
                start_time=start_time
            )

    async def handle_delete_model(
        self,
        model_name: str,
        user_id: Optional[str] = None,
        request: Optional[Request] = None,
        db: Optional[AsyncSession] = None
    ) -> None:
        """
        处理删除模型请求（管理员）
        
        Args:
            model_name: 模型名称
            user_id: 用户ID
            request: FastAPI请求对象
            db: 数据库会话
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="管理员删除模型",
                user_id=user_id,
                request=request,
                extra_data={"model_name": model_name}
            )
            
            # 调用服务层删除模型
            await self.model_service.delete_model(db, model_name)
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="管理员删除模型",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"model_name": model_name}
            )
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="管理员删除模型",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"model_name": model_name}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="管理员删除模型",
                user_id=user_id,
                extra_data={"model_name": model_name},
                start_time=start_time
            )

    async def handle_test_model(
        self,
        model_name: str,
        user_id: Optional[str] = None,
        request: Optional[Request] = None,
        db: Optional[AsyncSession] = None
    ) -> Dict[str, Any]:
        """
        处理测试模型请求（管理员）
        
        Args:
            model_name: 模型名称
            user_id: 用户ID
            request: FastAPI请求对象
            db: 数据库会话
            
        Returns:
            Dict[str, Any]: 测试结果
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="管理员测试模型",
                user_id=user_id,
                request=request,
                extra_data={"model_name": model_name}
            )
            
            # 获取模型配置
            model = await self.model_service.get_model_by_name(db, model_name)
            if not model:
                raise HTTPException(status_code=404, detail=f"模型不存在: {model_name}")
            
            if not model.enabled:
                raise HTTPException(status_code=400, detail="模型已禁用，无法测试")
            
            # 委托给测试服务
            test_service = ModelTestService()
            test_result = await test_service.test_saved_model(model)
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="管理员测试模型",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={
                    "model_name": model_name,
                    "test_successful": bool(test_result.get("test_successful", True))
                }
            )
            
            return {
                "success": bool(test_result.get("test_successful", True)),
                "message": "模型测试成功" if bool(test_result.get("test_successful", True)) else "模型测试未通过",
                "model_name": model.name,
                "model_type": model.model_type,
                "base_url": getattr(model, "base_url", None),
                "test_result": test_result,
            }
            
        except HTTPException:
            raise
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="管理员测试模型",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"model_name": model_name}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="管理员测试模型",
                user_id=user_id,
                extra_data={"model_name": model_name},
                start_time=start_time
            )

    async def handle_test_model_config(
        self,
        payload: Dict[str, Any],
        user_id: Optional[str] = None,
        request: Optional[Request] = None
    ) -> Dict[str, Any]:
        """
        处理测试模型配置请求（管理员）
        
        Args:
            payload: 模型配置数据
            user_id: 用户ID
            request: FastAPI请求对象
            
        Returns:
            Dict[str, Any]: 测试结果
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="管理员测试模型配置",
                user_id=user_id,
                request=request,
                extra_data={
                    "model_type": payload.get("model_type"),
                    "provider": payload.get("provider"),
                    "base_url": payload.get("base_url")
                }
            )
            
            # 验证必要的字段
            required_fields = ["model_type", "provider", "base_url"]
            for field in required_fields:
                if not payload.get(field):
                    raise HTTPException(status_code=400, detail=f"缺少必要字段: {field}")
            
            # 将API密钥添加到payload中
            api_key = payload.get("api_key")
            if not api_key:
                raise HTTPException(status_code=400, detail="缺少API密钥")
            payload["api_key"] = api_key
            
            # 委托给测试服务
            test_service = ModelTestService()
            test_result = await test_service.test_config(payload)
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="管理员测试模型配置",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={
                    "model_type": payload.get("model_type"),
                    "provider": payload.get("provider"),
                    "test_successful": bool(test_result.get("test_successful", True))
                }
            )
            
            return {
                "success": bool(test_result.get("test_successful", True)),
                "message": "模型配置测试成功" if bool(test_result.get("test_successful", True)) else "模型配置测试未通过",
                "model_type": payload.get("model_type"),
                "provider": payload.get("provider"),
                "base_url": payload.get("base_url"),
                "test_result": test_result,
            }
            
        except HTTPException:
            raise
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="管理员测试模型配置",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={
                    "model_type": payload.get("model_type"),
                    "provider": payload.get("provider")
                }
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="管理员测试模型配置",
                user_id=user_id,
                extra_data={
                    "model_type": payload.get("model_type"),
                    "provider": payload.get("provider")
                },
                start_time=start_time
            )