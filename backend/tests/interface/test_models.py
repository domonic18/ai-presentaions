"""
AI模型管理接口集成测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.models
class TestModels:
    """AI模型管理接口测试类"""
    
    def test_get_available_models_success(self, authenticated_user):
        """测试获取可用AI模型列表成功"""
        client = authenticated_user["client"]

        response = client.get("/models")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "text_models" in data
        assert "image_models" in data
        assert "embedding_models" in data
        assert "defaults" in data
        
        # 验证数据类型
        assert isinstance(data["text_models"], list)
        assert isinstance(data["image_models"], list)
        assert isinstance(data["embedding_models"], list)
        assert isinstance(data["defaults"], dict)
        
        # 如果有模型配置，验证模型信息结构
        if data["text_models"]:
            text_model = data["text_models"][0]
            assert "name" in text_model
            assert "provider" in text_model
            assert "description" in text_model
            assert "enabled" in text_model
            # 确保API密钥不会暴露给客户端
            assert "api_key" not in text_model
            assert "base_url" not in text_model
        
        if data["image_models"]:
            image_model = data["image_models"][0]
            assert "name" in image_model
            assert "provider" in image_model
            assert "description" in image_model
            assert "enabled" in image_model
            # 确保API密钥不会暴露给客户端
            assert "api_key" not in image_model
            assert "base_url" not in image_model
    
    def test_get_available_models_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取模型列表"""
        response = client.get("/models")
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]
    
    def test_models_response_structure(self, authenticated_user):
        """测试模型响应结构的完整性"""
        client = authenticated_user["client"]
        
        response = client.get("/models")
        assert response.status_code == 200
        data = response.json()
        
        # 验证每个模型类型都是列表
        for model_type in ["text_models", "image_models", "embedding_models"]:
            assert isinstance(data[model_type], list)
            
            # 验证每个模型的字段
            for model in data[model_type]:
                required_fields = ["name", "provider", "description", "enabled"]
                for field in required_fields:
                    assert field in model, f"模型 {model.get('name', 'unknown')} 缺少字段 {field}"
                
                # 验证字段类型
                assert isinstance(model["name"], str)
                assert isinstance(model["provider"], str) 
                assert isinstance(model["description"], str)
                assert isinstance(model["enabled"], bool)
        
        # 验证默认配置结构
        defaults = data["defaults"]
        if defaults:
            # 如果有默认配置，应该包含相应的模型名称
            for key in ["text_model", "image_model", "embedding_model"]:
                if key in defaults:
                    assert isinstance(defaults[key], str)
    
    def test_get_default_models_success(self, authenticated_user):
        """测试获取默认模型配置成功"""
        client = authenticated_user["client"]
        
        response = client.get("/models/defaults")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "defaults" in data
        assert isinstance(data["defaults"], dict)
        
        # 如果有默认配置，验证结构
        defaults = data["defaults"]
        if defaults:
            for key, value in defaults.items():
                assert isinstance(value, str), f"默认配置 {key} 应该是字符串类型"
    
    def test_get_models_with_type_filter(self, authenticated_user):
        """测试按类型过滤模型"""
        client = authenticated_user["client"]
        
        # 测试文本模型过滤
        response = client.get("/models?model_type=text")
        assert response.status_code == 200
        data = response.json()
        
        assert "models" in data
        assert "type" in data
        assert data["type"] == "text"
        assert isinstance(data["models"], list)
        
        # 验证返回的都是文本模型
        for model in data["models"]:
            assert "name" in model
            assert "provider" in model
            assert "description" in model
    
    def test_get_models_with_invalid_type_filter(self, authenticated_user):
        """测试无效的模型类型过滤"""
        client = authenticated_user["client"]
        
        response = client.get("/models?model_type=invalid_type")
        assert response.status_code == 200
        data = response.json()
        
        assert "models" in data
        assert "type" in data
        assert data["type"] == "invalid_type"
        assert isinstance(data["models"], list)
        assert len(data["models"]) == 0  # 应该返回空列表 