"""
AI模型管理接口集成测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.models
class TestModelsMainPath:
    """AI模型管理接口主路径测试类 - 测试正常的业务流程"""
    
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

    def test_get_text_models_only(self, authenticated_user):
        """测试只获取文本模型"""
        client = authenticated_user["client"]
        
        response = client.get("/models?model_type=text")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "models" in data
        assert "type" in data
        assert data["type"] == "text"
        
        # 验证返回的都是文本模型
        models = data["models"]
        assert isinstance(models, list)
        
        for model in models:
            assert "name" in model
            assert "provider" in model
            assert "enabled" in model
            assert "description" in model

    def test_get_image_models_only(self, authenticated_user):
        """测试只获取图像模型"""
        client = authenticated_user["client"]
        
        response = client.get("/models?model_type=image")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "models" in data
        assert "type" in data
        assert data["type"] == "image"
        
        # 验证返回的都是图像模型
        models = data["models"]
        assert isinstance(models, list)
        
        for model in models:
            assert "name" in model
            assert "provider" in model
            assert "enabled" in model
            assert "description" in model

    def test_get_embedding_models_only(self, authenticated_user):
        """测试只获取嵌入模型"""
        client = authenticated_user["client"]
        
        response = client.get("/models?model_type=embedding")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "models" in data
        assert "type" in data
        assert data["type"] == "embedding"
        
        # 验证返回的都是嵌入模型
        models = data["models"]
        assert isinstance(models, list)
        
        for model in models:
            assert "name" in model
            assert "provider" in model
            assert "enabled" in model
            assert "description" in model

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

    def test_model_configuration_consistency(self, authenticated_user):
        """测试模型配置的一致性"""
        client = authenticated_user["client"]
        
        response = client.get("/models")
        assert response.status_code == 200
        data = response.json()
        
        # 获取默认配置
        defaults = data["defaults"]
        
        # 验证默认模型是否在可用模型列表中
        if defaults:
            # 检查默认文本模型
            if "text_model" in defaults and defaults["text_model"]:
                text_model_names = [m["name"] for m in data["text_models"] if m["enabled"]]
                assert defaults["text_model"] in text_model_names, "默认文本模型应该在启用的模型列表中"
            
            # 检查默认图像模型
            if "image_model" in defaults and defaults["image_model"]:
                image_model_names = [m["name"] for m in data["image_models"] if m["enabled"]]
                assert defaults["image_model"] in image_model_names, "默认图像模型应该在启用的模型列表中"

    def test_models_api_trailing_slash(self, authenticated_user):
        """测试带尾部斜杠的模型API"""
        client = authenticated_user["client"]
        
        # 测试带尾部斜杠的访问
        response = client.get("/models/")
        
        assert response.status_code == 200
        data = response.json()
        
        # 应该返回相同的结构
        assert "text_models" in data
        assert "image_models" in data
        assert "embedding_models" in data
        assert "defaults" in data


@pytest.mark.integration
@pytest.mark.models
@pytest.mark.edge_cases
class TestModelsEdgeCases:
    """AI模型管理接口异常边界测试类 - 测试异常情况和边界条件"""

    def test_get_available_models_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取模型列表"""
        response = client.get("/models")
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]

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

    def test_get_models_invalid_type(self, authenticated_user):
        """测试获取无效类型的模型"""
        client = authenticated_user["client"]
        
        response = client.get("/models?model_type=invalid_type")
        
        assert response.status_code == 200
        data = response.json()
        
        # 对于无效类型，应该返回空列表
        assert "models" in data
        assert "type" in data
        assert data["type"] == "invalid_type"
        assert len(data["models"]) == 0

    def test_models_api_unauthorized(self, client):
        """测试未认证时访问模型API"""
        response = client.get("/models")
        assert response.status_code in [401, 403]
        
        response = client.get("/models/defaults")
        assert response.status_code in [401, 403]

    def test_models_api_error_handling(self, authenticated_user):
        """测试模型API的错误处理"""
        client = authenticated_user["client"]
        
        # 即使AI服务出错，也应该返回基本结构而不是500错误
        response = client.get("/models")
        
        # 应该成功返回或者返回可预期的错误
        assert response.status_code in [200, 500, 503]
        
        if response.status_code == 200:
            data = response.json()
            # 即使是空配置，也应该有基本结构
            assert isinstance(data, dict)
            assert "text_models" in data or "models" in data

    def test_model_data_structure_validation(self, authenticated_user):
        """测试模型数据结构验证"""
        client = authenticated_user["client"]
        
        response = client.get("/models")
        assert response.status_code == 200
        data = response.json()
        
        # 验证数据结构的严格性
        for model_type in ["text_models", "image_models", "embedding_models"]:
            models = data[model_type]
            for model in models:
                # 验证必需字段存在且非空（如果有模型的话）
                if models:  # 只在有模型时验证
                    assert model.get("name"), f"{model_type}的模型名称不能为空"
                    assert model.get("provider"), f"{model_type}的模型提供商不能为空"
                    assert isinstance(model.get("enabled"), bool), f"{model_type}的模型enabled字段必须是布尔值"
                    # description可以为空，但必须是字符串
                    assert isinstance(model.get("description", ""), str), f"{model_type}的模型描述必须是字符串" 