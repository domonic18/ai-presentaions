"""
测试数据生成和验证工具
提供标准化的测试数据生成器和验证器，供所有测试使用
"""

import uuid
import random
import string
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

class TestDataGenerator:
    """测试数据生成器"""
    
    @staticmethod
    def generate_user_data(
        email: Optional[str] = None,
        password: Optional[str] = None,
        name: Optional[str] = None
    ) -> Dict[str, str]:
        """生成用户测试数据"""
        random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        
        if not email:
            email = f"test-{random_str}@example.com"
        
        return {
            "email": email,
            "password": password or "Test@123456",
            "name": name or f"测试用户_{random_str}"
        }
    
    @staticmethod
    def generate_presentation_data(
        title: Optional[str] = None,
        description: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """生成演示文稿测试数据"""
        random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        
        return {
            "id": str(uuid.uuid4()),
            "title": title or f"测试演示文稿_{random_str}",
            "description": description or f"这是一个测试演示文稿的描述_{random_str}",
            "user_id": user_id or str(uuid.uuid4()),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "status": "draft",
            "theme_id": "default",
            "slides": []
        }
    
    @staticmethod
    def generate_slide_data(
        presentation_id: Optional[str] = None,
        content: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """生成幻灯片测试数据"""
        return {
            "id": str(uuid.uuid4()),
            "presentation_id": presentation_id or str(uuid.uuid4()),
            "index": random.randint(0, 10),
            "content": content or {
                "type": "text",
                "text": "测试幻灯片内容"
            },
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
    
    @staticmethod
    def generate_image_data(
        prompt: Optional[str] = None,
        model: Optional[str] = None,
        width: int = 1024,
        height: int = 768
    ) -> Dict[str, Any]:
        """生成图片测试数据"""
        return {
            "id": str(uuid.uuid4()),
            "prompt": prompt or "测试图片生成提示词",
            "model": model or "test_model",
            "width": width,
            "height": height,
            "status": "completed",
            "url": f"https://test-bucket.cos.test-region.myqcloud.com/test/{uuid.uuid4()}.jpg",
            "created_at": datetime.now().isoformat()
        }
    
    @staticmethod
    def generate_file_data(
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
        size: Optional[int] = None
    ) -> Dict[str, Any]:
        """生成文件测试数据"""
        if not filename:
            ext = random.choice(['.txt', '.pdf', '.doc', '.jpg', '.png'])
            filename = f"test_file_{uuid.uuid4().hex[:8]}{ext}"
        
        return {
            "id": str(uuid.uuid4()),
            "filename": filename,
            "content_type": content_type or "application/octet-stream",
            "size": size or random.randint(1024, 1024*1024),
            "url": f"https://test-bucket.cos.test-region.myqcloud.com/uploads/{filename}",
            "created_at": datetime.now().isoformat()
        }

class TestDataValidator:
    """测试数据验证器"""
    
    @staticmethod
    def validate_user_data(data: Dict[str, Any]) -> bool:
        """验证用户数据结构"""
        required_fields = {"email", "password", "name"}
        return all(field in data for field in required_fields)
    
    @staticmethod
    def validate_presentation_data(data: Dict[str, Any]) -> bool:
        """验证演示文稿数据结构"""
        required_fields = {
            "id", "title", "description", "user_id",
            "created_at", "updated_at", "status", "theme_id"
        }
        return all(field in data for field in required_fields)
    
    @staticmethod
    def validate_slide_data(data: Dict[str, Any]) -> bool:
        """验证幻灯片数据结构"""
        required_fields = {
            "id", "presentation_id", "index",
            "content", "created_at", "updated_at"
        }
        return all(field in data for field in required_fields)
    
    @staticmethod
    def validate_image_data(data: Dict[str, Any]) -> bool:
        """验证图片数据结构"""
        required_fields = {
            "id", "prompt", "model", "width", "height",
            "status", "url", "created_at"
        }
        return all(field in data for field in required_fields)
    
    @staticmethod
    def validate_file_data(data: Dict[str, Any]) -> bool:
        """验证文件数据结构"""
        required_fields = {
            "id", "filename", "content_type",
            "size", "url", "created_at"
        }
        return all(field in data for field in required_fields)

class TestAssertions:
    """测试断言辅助类"""
    
    @staticmethod
    def assert_datetime_recent(dt_str: str, max_age_seconds: int = 60) -> bool:
        """断言日期时间是最近的"""
        dt = datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        age = datetime.now() - dt
        return age <= timedelta(seconds=max_age_seconds)
    
    @staticmethod
    def assert_valid_uuid(uuid_str: str) -> bool:
        """断言是有效的UUID"""
        try:
            uuid.UUID(uuid_str)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def assert_valid_url(url: str) -> bool:
        """断言是有效的URL"""
        return url.startswith(('http://', 'https://'))
    
    @staticmethod
    def assert_error_response(
        response: Dict[str, Any],
        expected_code: Optional[str] = None,
        expected_message: Optional[str] = None
    ) -> bool:
        """断言错误响应格式"""
        if not isinstance(response, dict):
            return False
        
        if 'code' not in response or 'message' not in response:
            return False
        
        if expected_code and response['code'] != expected_code:
            return False
        
        if expected_message and response['message'] != expected_message:
            return False
        
        return True
