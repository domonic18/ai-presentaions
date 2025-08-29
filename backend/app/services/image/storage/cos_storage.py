"""
腾讯云COS存储适配器
实现BaseStorage接口，提供统一的COS存储服务
"""

import asyncio
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import aiohttp

from app.core.config import settings
from app.core.logging import get_logger
from .base_storage import (
    BaseStorage, UploadResult, DownloadResult, StorageError
)

logger = get_logger(__name__)


class COSStorage(BaseStorage):
    """腾讯云COS存储实现"""
    
    def __init__(self):
        self.config = settings
        self.logger = logger
        
        # 验证配置
        if not self._validate_config():
            raise StorageError("COS配置不完整，请检查环境变量", "CONFIG_ERROR")
        
        # 导入腾讯云SDK（延迟导入，避免启动时错误）
        try:
            from qcloud_cos import CosConfig, CosS3Client
            self._client = self._create_client(CosConfig, CosS3Client)
        except ImportError:
            logger.warning("腾讯云COS SDK未安装，将使用模拟模式")
            self._client = None
    
    def _validate_config(self) -> bool:
        """验证COS配置完整性"""
        required_fields = [
            "cos_secret_id", "cos_secret_key", "cos_bucket", "cos_region"
        ]
        
        for field in required_fields:
            if not getattr(self.config, field, None):
                logger.error(f"COS配置缺少字段: {field}")
                return False
        
        return True
    
    def _create_client(self, CosConfig, CosS3Client):
        """创建COS客户端"""
        cos_config = CosConfig(
            Region=self.config.cos_region,
            SecretId=self.config.cos_secret_id,
            SecretKey=self.config.cos_secret_key,
            Scheme='https'
        )
        return CosS3Client(cos_config)
    
    async def upload(
        self, 
        data: bytes, 
        key: str, 
        mime_type: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> UploadResult:
        """
        上传文件到COS
        
        Args:
            data: 文件数据
            key: 存储键
            mime_type: MIME类型
            metadata: 可选的元数据
            
        Returns:
            UploadResult: 上传结果
        """
        if not self._client:
            raise StorageError("COS客户端未初始化", "CLIENT_ERROR")
        
        try:
            # 准备上传参数
            upload_params = {
                'Bucket': self.config.cos_bucket,
                'Key': key,
                'Body': data,
                'ContentType': mime_type
            }
            
            # 添加元数据
            if metadata:
                upload_params['Metadata'] = metadata
            
            # 执行上传
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self._client.put_object(**upload_params)
            )
            
            # 构建结果
            upload_url = (
                f"https://{self.config.cos_bucket}."
                f"cos.{self.config.cos_region}.myqcloud.com/{key}"
            )
            
            return UploadResult(
                key=key,
                url=upload_url,
                size=len(data),
                mime_type=mime_type,
                bucket=self.config.cos_bucket,
                region=self.config.cos_region,
                etag=response.get('ETag', '').strip('\"'),
                uploaded_at=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"COS上传失败: {str(e)}", extra_data={'key': key})
            raise StorageError(f"上传文件失败: {str(e)}", "UPLOAD_ERROR")
    
    async def download(self, key: str) -> DownloadResult:
        """
        从COS下载文件
        
        Args:
            key: 存储键
            
        Returns:
            DownloadResult: 下载结果
        """
        if not self._client:
            raise StorageError("COS客户端未初始化", "CLIENT_ERROR")
        
        try:
            # 执行下载
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self._client.get_object(
                    Bucket=self.config.cos_bucket,
                    Key=key
                )
            )
            
            # 读取数据
            data = response['Body'].read()
            
            return DownloadResult(
                data=data,
                size=len(data),
                mime_type=response.get(
                    'ContentType', 'application/octet-stream'
                ),
                last_modified=response.get('LastModified'),
                etag=response.get('ETag', '').strip('\"')
            )
            
        except Exception as e:
            logger.error(f"COS下载失败: {str(e)}", extra_data={'key': key})
            raise StorageError(f"下载文件失败: {str(e)}", "DOWNLOAD_ERROR")
    
    async def delete(self, key: str) -> bool:
        """
        从COS删除文件
        
        Args:
            key: 存储键
            
        Returns:
            bool: 删除是否成功
        """
        if not self._client:
            raise StorageError("COS客户端未初始化", "CLIENT_ERROR")
        
        try:
            # 执行删除
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self._client.delete_object(
                    Bucket=self.config.cos_bucket,
                    Key=key
                )
            )
            
            logger.info(f"COS文件删除成功: {key}")
            return True
            
        except Exception as e:
            logger.error(f"COS删除失败: {str(e)}", extra_data={'key': key})
            raise StorageError(f"删除文件失败: {str(e)}", "DELETE_ERROR")
    
    async def generate_url(
        self, 
        key: str, 
        expires: int = 3600,
        operation: str = "get"
    ) -> str:
        """
        生成预签名访问URL
        
        Args:
            key: 存储键
            expires: 过期时间（秒）
            operation: 操作类型（get/put等）
            
        Returns:
            str: 预签名URL
        """
        if not self._client:
            raise StorageError("COS客户端未初始化", "CLIENT_ERROR")
        
        try:
            # 生成预签名URL
            loop = asyncio.get_event_loop()
            
            if operation.lower() == "get":
                url = await loop.run_in_executor(
                    None,
                    lambda: self._client.get_presigned_download_url(
                        Bucket=self.config.cos_bucket,
                        Key=key,
                        Expired=expires
                    )
                )
            elif operation.lower() == "put":
                url = await loop.run_in_executor(
                    None,
                    lambda: self._client.get_presigned_upload_url(
                        Bucket=self.config.cos_bucket,
                        Key=key,
                        Expired=expires
                    )
                )
            else:
                raise StorageError(
                    f"不支持的操作类型: {operation}", "INVALID_OPERATION"
                )
            
            return url
            
        except Exception as e:
            logger.error(f"COS生成URL失败: {str(e)}", extra_data={'key': key})
            raise StorageError(f"生成访问URL失败: {str(e)}", "URL_ERROR")
    
    async def exists(self, key: str) -> bool:
        """
        检查文件是否存在
        
        Args:
            key: 存储键
            
        Returns:
            bool: 文件是否存在
        """
        if not self._client:
            raise StorageError("COS客户端未初始化", "CLIENT_ERROR")
        
        try:
            # 检查文件是否存在
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self._client.head_object(
                    Bucket=self.config.cos_bucket,
                    Key=key
                )
            )
            return True
            
        except Exception:
            return False
    
    async def get_metadata(self, key: str) -> Dict[str, Any]:
        """
        获取文件元数据
        
        Args:
            key: 存储键
            
        Returns:
            Dict[str, Any]: 文件元数据
        """
        if not self._client:
            raise StorageError("COS客户端未初始化", "CLIENT_ERROR")
        
        try:
            # 获取文件头信息
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self._client.head_object(
                    Bucket=self.config.cos_bucket,
                    Key=key
                )
            )
            
            return {
                'content_type': response.get('ContentType'),
                'content_length': response.get('ContentLength'),
                'etag': response.get('ETag', '').strip('\"'),
                'last_modified': response.get('LastModified'),
                'metadata': response.get('Metadata', {})
            }
            
        except Exception as e:
            logger.error(f"COS获取元数据失败: {str(e)}", extra_data={'key': key})
            raise StorageError(f"获取文件元数据失败: {str(e)}", "METADATA_ERROR")