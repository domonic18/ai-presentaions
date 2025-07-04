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
            "number_of_cards": 5,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data)
        
        # 验证响应状态
        assert response.status_code == 200
        
        # 验证响应头
        assert response.headers["Content-Type"] == "text/event-stream"
        assert response.headers["Cache-Control"] == "no-cache"
        assert response.headers["Connection"] == "keep-alive"
        assert response.headers["Access-Control-Allow-Origin"] == "*"
        
        # 由于是流式响应，无法直接验证内容，但可以检查响应是否成功启动
        assert response.is_closed is False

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


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.outline
@pytest.mark.markdown
@pytest.mark.edge_cases
class TestOutlineMarkdownEdgeCases:
    """Markdown大纲生成接口异常边界测试类 - 测试异常情况和边界条件"""

    def test_generate_outline_markdown_missing_required_fields(self, authenticated_user):
        """测试缺少必填字段时的错误处理"""
        client = authenticated_user["client"]
        
        # 缺少prompt
        outline_data_no_prompt = {
            "number_of_cards": 5,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data_no_prompt)
        assert response.status_code == 422
        
        # 缺少number_of_cards
        outline_data_no_cards = {
            "prompt": "测试主题",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data_no_cards)
        assert response.status_code == 422
        
        # 缺少language
        outline_data_no_language = {
            "prompt": "测试主题",
            "number_of_cards": 5
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data_no_language)
        assert response.status_code == 422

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

    def test_generate_outline_markdown_unauthorized(self, client: HTTPTestClient):
        """测试未认证时生成大纲"""
        outline_data = {
            "prompt": "未认证测试",
            "number_of_cards": 3,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline/markdown", json=outline_data)
        assert response.status_code in [401, 403] 