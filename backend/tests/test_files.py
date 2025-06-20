"""
文件上传接口集成测试
"""

import io
import pytest
from tests.conftest import HTTPTestClient
from PIL import Image


@pytest.mark.integration
@pytest.mark.files
class TestFiles:
    """文件上传接口集成测试类"""
    
    def test_upload_image_success(self, authenticated_user):
        """测试上传图片成功"""
        client = authenticated_user["client"]
        
        # 创建一个测试图片
        image = Image.new('RGB', (100, 100), color='red')
        img_bytes = io.BytesIO()
        image.save(img_bytes, format='PNG')
        img_bytes.seek(0)  # 重置文件指针到开头
        
        # 构建正确的files字典，包含文件名、内容和MIME类型
        files = {"file": ("test.png", img_bytes.getvalue(), "image/png")}
        
        # 使用client的upload_file方法确保认证头部正确传递
        response = client.upload_file("/files/upload", files)
        
        assert response.status_code == 200
        data = response.json()
        assert "file_url" in data
        assert "file_name" in data
        assert "file_size" in data
        assert "content_type" in data
        assert data["content_type"] == "image/png"
    
    def test_upload_document_success(self, authenticated_user):
        """测试上传文档成功"""
        client = authenticated_user["client"]
        
        # 创建一个测试文档
        doc_content = b"This is a test document content"
        
        files = {"file": ("test.txt", doc_content, "text/plain")}
        
        response = client.upload_file("/files/upload", files)
        
        assert response.status_code == 200
        data = response.json()
        assert "file_url" in data
        assert data["content_type"] == "text/plain"
    
    def test_upload_file_too_large(self, authenticated_user):
        """测试上传文件过大"""
        client = authenticated_user["client"]
        
        # 创建一个超大文件 (假设限制是10MB)
        large_content = b"x" * (11 * 1024 * 1024)  # 11MB
        
        files = {"file": ("large.txt", large_content, "text/plain")}
        
        response = client.upload_file("/files/upload", files)
        
        assert response.status_code == 413  # Payload Too Large
        assert "文件过大" in response.json()["detail"]
    
    def test_upload_invalid_file_type(self, authenticated_user):
        """测试上传不支持的文件类型"""
        client = authenticated_user["client"]
        
        # 创建一个不支持的文件类型
        exe_content = b"fake executable content"
        
        files = {"file": ("malware.exe", exe_content, "application/x-executable")}
        
        response = client.upload_file("/files/upload", files)
        
        assert response.status_code == 400
        assert "不支持的文件类型" in response.json()["detail"]
    
    def test_upload_file_unauthorized(self, client: HTTPTestClient):
        """测试未认证时上传文件"""
        # 创建一个测试文件
        test_content = b"test content"
        
        files = {"file": ("test.txt", test_content, "text/plain")}
        
        response = client.upload_file("/files/upload", files)
        
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]
        error_detail = response.json()["detail"]
        assert any(word in error_detail.lower() for word in ["not authenticated", "未认证", "unauthorized", "forbidden"])
    
    def test_upload_no_file(self, authenticated_user):
        """测试不提供文件时上传"""
        client = authenticated_user["client"]
        
        response = client.post("/files/upload")
        
        assert response.status_code == 422  # Validation error
    
    def test_upload_empty_file(self, authenticated_user):
        """测试上传空文件"""
        client = authenticated_user["client"]
        
        # 创建一个空文件
        files = {"file": ("empty.txt", b"", "text/plain")}
        
        response = client.upload_file("/files/upload", files)
        
        assert response.status_code == 400
        assert "文件不能为空" in response.json()["detail"] 