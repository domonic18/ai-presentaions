"""
文件上传接口测试
"""

import io
import pytest
from fastapi.testclient import TestClient
from PIL import Image


class TestFiles:
    """文件上传接口测试类"""
    
    def test_upload_image_success(self, client: TestClient, authenticated_user):
        """测试上传图片成功"""
        user, token = authenticated_user
        
        # 创建一个测试图片
        image = Image.new('RGB', (100, 100), color='red')
        img_bytes = io.BytesIO()
        image.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        files = {"file": ("test.png", img_bytes, "image/png")}
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.post("/api/v1/files/upload", files=files, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "file_url" in data
        assert "file_name" in data
        assert "file_size" in data
        assert "content_type" in data
        assert data["content_type"] == "image/png"
    
    def test_upload_document_success(self, client: TestClient, authenticated_user):
        """测试上传文档成功"""
        user, token = authenticated_user
        
        # 创建一个测试文档
        doc_content = b"This is a test document content"
        doc_bytes = io.BytesIO(doc_content)
        
        files = {"file": ("test.txt", doc_bytes, "text/plain")}
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.post("/api/v1/files/upload", files=files, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "file_url" in data
        assert data["content_type"] == "text/plain"
    
    def test_upload_file_too_large(self, client: TestClient, authenticated_user):
        """测试上传文件过大"""
        user, token = authenticated_user
        
        # 创建一个超大文件 (假设限制是10MB)
        large_content = b"x" * (11 * 1024 * 1024)  # 11MB
        large_bytes = io.BytesIO(large_content)
        
        files = {"file": ("large.txt", large_bytes, "text/plain")}
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.post("/api/v1/files/upload", files=files, headers=headers)
        
        assert response.status_code == 413  # Payload Too Large
        assert "文件过大" in response.json()["detail"]
    
    def test_upload_invalid_file_type(self, client: TestClient, authenticated_user):
        """测试上传不支持的文件类型"""
        user, token = authenticated_user
        
        # 创建一个不支持的文件类型
        exe_content = b"fake executable content"
        exe_bytes = io.BytesIO(exe_content)
        
        files = {"file": ("malware.exe", exe_bytes, "application/x-executable")}
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.post("/api/v1/files/upload", files=files, headers=headers)
        
        assert response.status_code == 400
        assert "不支持的文件类型" in response.json()["detail"]
    
    def test_upload_file_unauthorized(self, client: TestClient):
        """测试未认证时上传文件"""
        # 创建一个测试文件
        test_content = b"test content"
        test_bytes = io.BytesIO(test_content)
        
        files = {"file": ("test.txt", test_bytes, "text/plain")}
        
        response = client.post("/api/v1/files/upload", files=files)
        
        assert response.status_code == 403
        assert "Not authenticated" in response.json()["detail"]
    
    def test_upload_no_file(self, client: TestClient, authenticated_user):
        """测试不提供文件时上传"""
        user, token = authenticated_user
        
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.post("/api/v1/files/upload", headers=headers)
        
        assert response.status_code == 422  # Validation error
    
    def test_upload_empty_file(self, client: TestClient, authenticated_user):
        """测试上传空文件"""
        user, token = authenticated_user
        
        # 创建一个空文件
        empty_bytes = io.BytesIO(b"")
        
        files = {"file": ("empty.txt", empty_bytes, "text/plain")}
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.post("/api/v1/files/upload", files=files, headers=headers)
        
        assert response.status_code == 400
        assert "文件不能为空" in response.json()["detail"] 