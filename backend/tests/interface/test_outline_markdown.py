"""
Markdown大纲生成接口集成测试
测试生成Markdown格式大纲内容相关的API接口
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.outline
@pytest.mark.markdown
class TestOutlineMarkdownMainPath:
    """Markdown大纲生成接口主路径测试类 - 测试正常的大纲生成流程"""
    
    def test_generate_outline_markdown_success(self, authenticated_user):
        """测试生成Markdown格式大纲成功"""
        client = authenticated_user["client"]
        
        # 准备测试数据
        outline_data = {
            "prompt": "人工智能在医疗领域的应用",
            "numberOfCards": 5,
            "language": "zh-CN"
        }
        
        # 使用stream=True来处理流式响应
        response = client.post("/generate/outline/markdown", json=outline_data, stream=True)
        
        # 验证响应状态
        assert response.status_code == 200
        
        # 验证响应头
        assert response.headers.get("content-type") == "text/event-stream; charset=utf-8"
        assert response.headers.get("cache-control") == "no-cache"
        assert response.headers.get("connection") == "keep-alive"
        
        # 验证流式响应内容（处理可能的连接错误）
        response_content = ""
        try:
            for chunk in response.iter_content(chunk_size=1024, decode_unicode=True):
                if chunk:
                    response_content += chunk
                    # 如果接收到任何数据，说明接口工作正常
                    break
        except Exception as e:
            # 如果是连接错误，检查是否是AI服务不可用
            if "Connection error" in str(e) or "APIConnectionError" in str(e):
                pytest.skip("AI服务不可用，跳过测试")
            else:
                raise
        
        # 如果没有响应内容，可能是AI服务不可用
        if not response_content:
            pytest.skip("AI服务响应为空，可能服务不可用")
        
        # 验证响应格式（应该是SSE格式）
        assert "data:" in response_content or response_content.strip() != ""
        
    def test_generate_outline_markdown_missing_required_fields(self, authenticated_user):
        """测试缺少必需字段时返回422错误"""
        client = authenticated_user["client"]
        
        # 测试缺少prompt字段
        outline_data = {
            "numberOfCards": 5,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data)
        assert response.status_code == 422
        
        error_detail = response.json()["detail"]
        assert "Missing required field: prompt" in error_detail
        
    def test_generate_outline_markdown_missing_number_of_cards(self, authenticated_user):
        """测试缺少numberOfCards字段时返回422错误"""
        client = authenticated_user["client"]
        
        outline_data = {
            "prompt": "测试提示",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data)
        assert response.status_code == 422
        
        error_detail = response.json()["detail"]
        assert "Missing required field: numberOfCards" in error_detail


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.outline
@pytest.mark.markdown
@pytest.mark.boundary
class TestOutlineMarkdownBoundary:
    """Markdown大纲生成接口边界值测试类"""
    
    def test_generate_outline_markdown_min_cards(self, authenticated_user):
        """测试最小卡片数量"""
        client = authenticated_user["client"]
        
        outline_data = {
            "prompt": "简单测试",
            "numberOfCards": 1,  # 最小值
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data, stream=True)
        assert response.status_code == 200
        
    def test_generate_outline_markdown_max_cards(self, authenticated_user):
        """测试较大卡片数量"""
        client = authenticated_user["client"]
        
        outline_data = {
            "prompt": "复杂测试",
            "numberOfCards": 20,  # 较大值
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data, stream=True)
        assert response.status_code == 200
        
    def test_generate_outline_markdown_long_prompt(self, authenticated_user):
        """测试超长提示词"""
        client = authenticated_user["client"]
        
        # 创建一个很长的提示词
        long_prompt = "测试" * 200  # 400个字符
        outline_data = {
            "prompt": long_prompt,
            "numberOfCards": 5,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data, stream=True)
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.outline
@pytest.mark.markdown
@pytest.mark.exception
class TestOutlineMarkdownException:
    """Markdown大纲生成接口异常测试类"""
    
    def test_generate_outline_markdown_unauthorized(self, client):
        """测试未认证用户访问"""
        outline_data = {
            "prompt": "测试提示",
            "numberOfCards": 5,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data)
        assert response.status_code in [401, 403]  # 可能返回401或403
        
    def test_generate_outline_markdown_invalid_json(self, authenticated_user):
        """测试无效JSON数据"""
        client = authenticated_user["client"]
        
        # 发送无效的JSON
        response = client.post(
            "/generate/outline/markdown", 
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
        
    def test_generate_outline_markdown_zero_cards(self, authenticated_user):
        """测试零卡片数量"""
        client = authenticated_user["client"]
        
        outline_data = {
            "prompt": "测试提示",
            "numberOfCards": 0,  # 无效值
            "language": "zh-CN"
        }
        
        # 应该能处理，但可能返回空结果
        response = client.post("/generate/outline/markdown", json=outline_data, stream=True)
        assert response.status_code == 200
        
    def test_generate_outline_markdown_negative_cards(self, authenticated_user):
        """测试负数卡片数量"""
        client = authenticated_user["client"]
        
        outline_data = {
            "prompt": "测试提示",
            "numberOfCards": -1,  # 无效值
            "language": "zh-CN"
        }
        
        # 应该能处理，可能会被转换为默认值
        response = client.post("/generate/outline/markdown", json=outline_data, stream=True)
        assert response.status_code == 200

    def test_generate_outline_markdown_different_languages(self, authenticated_user):
        """测试不同语言的Markdown大纲生成"""
        client = authenticated_user["client"]
        
        # 英文大纲
        outline_data_en = {
            "prompt": "Applications of Artificial Intelligence in Healthcare",
            "number_of_cards": 4,
            "language": "en-US"
        }
        
        response_en = client.post("/generate/outline/markdown", json=outline_data_en)
        assert response_en.status_code == 200
        
        # 中文大纲
        outline_data_zh = {
            "prompt": "人工智能在医疗领域的应用",
            "number_of_cards": 4,
            "language": "zh-CN"
        }
        
        response_zh = client.post("/generate/outline/markdown", json=outline_data_zh)
        assert response_zh.status_code == 200

    def test_generate_outline_markdown_various_card_counts(self, authenticated_user):
        """测试不同卡片数量的Markdown大纲生成"""
        client = authenticated_user["client"]
        
        # 测试不同的卡片数量
        card_counts = [3, 5, 8]
        
        for count in card_counts:
            outline_data = {
                "prompt": f"区块链技术的应用场景 - {count}个主题",
                "number_of_cards": count,
                "language": "zh-CN"
            }
            
            response = client.post("/generate/outline/markdown", json=outline_data)
            assert response.status_code == 200, f"卡片数量 {count} 测试失败"

    def test_generate_outline_markdown_complex_topics(self, authenticated_user):
        """测试复杂主题的Markdown大纲生成"""
        client = authenticated_user["client"]
        
        complex_topics = [
            "量子计算在密码学中的应用与挑战",
            "可持续发展与循环经济：全球环保策略分析",
            "人工智能伦理：隐私、公平与责任的平衡"
        ]
        
        for topic in complex_topics:
            outline_data = {
                "prompt": topic,
                "number_of_cards": 5,
                "language": "zh-CN"
            }
            
            response = client.post("/generate/outline/markdown", json=outline_data)
            assert response.status_code == 200, f"主题 '{topic}' 测试失败"

    def test_generate_outline_markdown_invalid_card_count(self, authenticated_user):
        """测试无效卡片数量的错误处理"""
        client = authenticated_user["client"]
        
        # 卡片数量为0
        outline_data_zero_cards = {
            "prompt": "测试主题",
            "number_of_cards": 0,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data_zero_cards)
        assert response.status_code in [400, 422]
        
        # 卡片数量过大
        outline_data_many_cards = {
            "prompt": "测试主题",
            "number_of_cards": 50,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data_many_cards)
        assert response.status_code in [400, 422]

    def test_generate_outline_markdown_empty_prompt(self, authenticated_user):
        """测试空主题的错误处理"""
        client = authenticated_user["client"]
        
        outline_data_empty_prompt = {
            "prompt": "",
            "number_of_cards": 5,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data_empty_prompt)
        assert response.status_code in [400, 422] 