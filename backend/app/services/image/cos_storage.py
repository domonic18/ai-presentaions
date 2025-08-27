"""
腾讯云COS存储服务
实现图片的COS存储管理，包括上传、下载、删除和预签名URL生成
"""

import asyncio
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
import aiohttp
import aiofiles

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class COSStorageService:
    """腾讯云COS存储服务"""
    
    def __init__(self):
        self.config = settings
        self.logger = logger
        
        # 验证配置
        if not self._validate_config():
            raise ValueError("COS配置不完整，请检查环境变量")
        
        # 导入腾讯云SDK（延迟导入，避免启动时错误）
        try:
            from qcloud_cos import CosConfig, CosS3Client
            self.CosS3Client = CosS3Client  # type: ignore
            self.CosConfig = CosConfig  # type: ignore
        except ImportError:
            logger.warning("腾讯云COS SDK未安装，将使用模拟模式")
            self.CosS3Client = None
            self.CosConfig = None
    
    def _validate_config(self) -> bool:
        """验证COS配置完整性"""
        required_fields = ["cos_secret_id", "cos_secret_key", "cos_bucket"]
        
        for field in required_fields:
            if not getattr(self.config, field):
                return False
        
        return True
    
    def _get_client(self):
        """获取COS客户端实例"""
        if not self.CosS3Client:
            raise RuntimeError("腾讯云COS SDK未安装")
        
        config = self.CosConfig(
            Region=self.config.cos_region,
            SecretId=self.config.cos_secret_id,
            SecretKey=self.config.cos_secret_key,
            Scheme=self.config.cos_scheme,
            Timeout=self.config.cos_timeout
        )
        
        # 类型提示：返回 CosS3Client 实例
        client: Any = self.CosS3Client(config)
        return client
    
    async def upload_image(
        self, 
        image_data: bytes, 
        user_id: str, 
        prompt: str,
        model_name: str,
        width: Optional[int] = None,
        height: Optional[int] = None,
        content_type: str = 'image/jpeg'
    ) -> Dict[str, Any]:
        """
        上传图片到COS
        
        Args:
            image_data: 图片二进制数据
            user_id: 用户ID
            prompt: 图片生成提示词
            model_name: 使用的模型名称
            width: 图片宽度
            height: 图片高度
            content_type: 内容类型
            
        Returns:
            上传结果字典
        """
        try:
            # 生成提示词哈希
            prompt_hash = self._generate_prompt_hash(prompt, model_name, width, height)
            
            # 生成存储路径
            date_str = datetime.now().strftime("%Y%m%d")
            filename = f"{prompt_hash}.{content_type.split('/')[-1]}"
            from app.core.cos import get_storage_path, get_cos_config
            cos_config = get_cos_config()
            cos_key = get_storage_path(cos_config, user_id, date_str, filename)
            
            # 上传到COS
            client = self._get_client()
            from app.core.cos import get_upload_headers, get_cos_config
            upload_headers = get_upload_headers(get_cos_config())
            
            response = client.put_object(
                Bucket=self.config.cos_bucket,
                Key=cos_key,
                Body=image_data,
                ContentType=content_type,
                **upload_headers
            )
            
            # 构建结果
            result = {
                'success': True,
                'cos_key': cos_key,
                'cos_bucket': self.config.cos_bucket,
                'cos_region': self.config.cos_region,
                'prompt_hash': prompt_hash,
                'etag': response.get('ETag', ''),
                'size': len(image_data),
                'url': self.generate_presigned_url(cos_key)
            }
            
            self.logger.info(
                f"图片上传COS成功: {cos_key}",
                extra_data={
                    "cos_key": cos_key,
                    "size": len(image_data),
                    "user_id": user_id
                }
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"图片上传COS失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'cos_key': None
            }
    
    async def download_image(self, cos_key: str) -> Optional[bytes]:
        """
        从COS下载图片
        
        Args:
            cos_key: COS对象键
            
        Returns:
            图片二进制数据
        """
        try:
            client = self._get_client()
            response = client.get_object(
                Bucket=self.config.cos_bucket,
                Key=cos_key
            )
            
            # 读取数据
            if hasattr(response, 'get_raw_stream'):
                return response.get_raw_stream().read()
            else:
                return response['Body'].read()
                
        except Exception as e:
            self.logger.error(f"从COS下载图片失败: {e}")
            return None
    
    async def delete_image(self, cos_key: str) -> bool:
        """
        删除COS中的图片
        
        Args:
            cos_key: COS对象键
            
        Returns:
            是否删除成功
        """
        try:
            client = self._get_client()
            client.delete_object(
                Bucket=self.config.cos_bucket,
                Key=cos_key
            )
            
            self.logger.info(f"图片删除COS成功: {cos_key}")
            return True
            
        except Exception as e:
            self.logger.error(f"删除COS图片失败: {e}")
            return False
    
    async def delete_images(self, cos_keys: List[str]) -> Dict[str, bool]:
        """
        批量删除COS中的图片
        
        Args:
            cos_keys: COS对象键列表
            
        Returns:
            删除结果字典
        """
        if not cos_keys:
            return {}
        
        try:
            client = self._get_client()
            objects = [{'Key': key} for key in cos_keys]
            
            response = client.delete_objects(
                Bucket=self.config.cos_bucket,
                Delete={'Objects': objects}
            )
            
            # 处理删除结果
            results = {}
            if 'Deleted' in response:
                for deleted in response['Deleted']:
                    results[deleted['Key']] = True
            if 'Errors' in response:
                for error in response['Errors']:
                    results[error['Key']] = False
            
            self.logger.info(f"批量删除COS图片完成: {len(cos_keys)}个")
            return results
            
        except Exception as e:
            self.logger.error(f"批量删除COS图片失败: {e}")
            return {key: False for key in cos_keys}
    
    def generate_presigned_url(
        self, 
        cos_key: str, 
        expires: Optional[int] = None,
        user_id: Optional[str] = None
    ) -> str:
        """
        生成预签名访问URL
        
        Args:
            cos_key: COS对象键
            expires: 过期时间（秒）
            user_id: 用户ID（用于权限验证）
            
        Returns:
            预签名URL
        """
        try:
            # 验证用户权限
            if user_id and not self._can_access_image(cos_key, user_id):
                raise PermissionError("无权访问此图片")
            
            expires = expires or self.config.cos_url_expires
            
            client = self._get_client()
            url = client.get_presigned_url(
                Method='GET',
                Bucket=self.config.cos_bucket,
                Key=cos_key,
                Expired=expires
            )
            
            return url
            
        except Exception as e:
            self.logger.error(f"生成预签名URL失败: {e}")
            # 返回基础URL作为降级方案
            return f"{self.config.base_url}/{cos_key}"
    
    def _generate_prompt_hash(
        self, 
        prompt: str, 
        model_name: str, 
        width: Optional[int] = None, 
        height: Optional[int] = None
    ) -> str:
        """
        生成提示词哈希值
        
        Args:
            prompt: 提示词
            model_name: 模型名称
            width: 宽度
            height: 高度
            
        Returns:
            SHA256哈希值
        """
        # 构建哈希输入
        hash_input = f"{prompt}|{model_name}"
        if width and height:
            hash_input += f"|{width}x{height}"
        
        # 生成SHA256哈希
        return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()
    
    def _can_access_image(self, cos_key: str, user_id: str) -> bool:
        """
        验证用户是否有权限访问图片
        
        Args:
            cos_key: COS对象键
            user_id: 用户ID
            
        Returns:
            是否有权限
        """
        # 如果未启用用户隔离，允许访问
        if not self.config.cos_user_isolation:
            return True
        
        # 从key中提取用户ID进行验证
        # 格式: images/{user_id}/{date}/{prompt_hash}.ext
        key_parts = cos_key.split('/')
        if len(key_parts) >= 3 and key_parts[0] == self.config.cos_images_prefix:
            image_user_id = key_parts[1]
            return image_user_id == user_id
        
        return False
    
    async def get_image_info(self, cos_key: str) -> Optional[Dict[str, Any]]:
        """
        获取图片信息
        
        Args:
            cos_key: COS对象键
            
        Returns:
            图片信息字典
        """
        try:
            client = self._get_client()
            response = client.head_object(
                Bucket=self.config.cos_bucket,
                Key=cos_key
            )
            
            return {
                'cos_key': cos_key,
                'size': response.get('Content-Length', 0),
                'content_type': response.get('Content-Type', ''),
                'etag': response.get('ETag', ''),
                'last_modified': response.get('Last-Modified', ''),
                'metadata': response.get('x-cos-meta-*', {})
            }
            
        except Exception as e:
            self.logger.error(f"获取COS图片信息失败: {e}")
            return None
    
    async def list_user_images(
        self, 
        user_id: str, 
        prefix: Optional[str] = None,
        max_keys: int = 100
    ) -> List[Dict[str, Any]]:
        """
        列出用户的图片
        
        Args:
            user_id: 用户ID
            prefix: 前缀过滤
            max_keys: 最大返回数量
            
        Returns:
            图片列表
        """
        try:
            client = self._get_client()
            
            # 构建前缀
            if not prefix:
                prefix = f"{self.config.cos_images_prefix}/{user_id}/"
            
            response = client.list_objects(
                Bucket=self.config.cos_bucket,
                Prefix=prefix,
                MaxKeys=max_keys
            )
            
            images = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    images.append({
                        'cos_key': obj['Key'],
                        'size': obj['Size'],
                        'last_modified': obj['LastModified'],
                        'etag': obj['ETag']
                    })
            
            return images
            
        except Exception as e:
            self.logger.error(f"列出用户COS图片失败: {e}")
            return []
    
    async def copy_image(
        self, 
        source_key: str, 
        dest_key: str,
        source_bucket: Optional[str] = None
    ) -> bool:
        """
        复制COS中的图片
        
        Args:
            source_key: 源对象键
            dest_key: 目标对象键
            source_bucket: 源存储桶（默认使用当前桶）
            
        Returns:
            是否复制成功
        """
        try:
            client = self._get_client()
            source_bucket = source_bucket or self.config.cos_bucket
            
            client.copy_object(
                Bucket=self.config.cos_bucket,
                Key=dest_key,
                CopySource={
                    'Bucket': source_bucket,
                    'Key': source_key
                }
            )
            
            self.logger.info(f"图片复制COS成功: {source_key} -> {dest_key}")
            return True
            
        except Exception as e:
            self.logger.error(f"复制COS图片失败: {e}")
            return False
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """
        获取存储统计信息
        
        Returns:
            统计信息字典
        """
        try:
            client = self._get_client()
            
            # 获取存储桶信息（验证连接性）
            client.head_bucket(Bucket=self.config.cos_bucket)
            
            return {
                'bucket_name': self.config.cos_bucket,
                'region': self.config.cos_region,
                'endpoint': self.config.endpoint,
                'base_url': self.config.base_url,
                'encryption_enabled': bool(self.config.cos_encryption_key_id),
                'user_isolation': self.config.cos_user_isolation
            }
            
        except Exception as e:
            self.logger.error(f"获取COS存储统计失败: {e}")
            return {
                'error': str(e),
                'bucket_name': self.config.cos_bucket
            }
