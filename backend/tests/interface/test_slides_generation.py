"""
XML幻灯片生成接口集成测试
测试生成XML格式幻灯片内容相关的API接口
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.slides
class TestSlidesGenerationMainPath:
    """XML幻灯片生成接口主路径测试类 - 测试正常的幻灯片生成流程"""
    
    def test_generate_slides_xml_success(self, authenticated_user):
        """测试生成XML格式幻灯片内容成功"""
        client = authenticated_user["client"]
        
        # 准备测试数据
        slides_data = {
            "title": "测试演示文稿",
            "outline": [
                "介绍人工智能的基本概念和发展历程",
                "探讨机器学习的核心算法和应用场景",
                "分析深度学习在图像识别领域的突破"
            ],
            "language": "zh-CN",
            "tone": "professional"
        }
        
        response = client.post("/generate/slides", json=slides_data)
        
        # 验证响应状态
        assert response.status_code == 200
        
        # 验证响应头
        assert response.headers["Content-Type"] == "text/event-stream"
        assert response.headers["Cache-Control"] == "no-cache"
        assert response.headers["Connection"] == "keep-alive"
        assert response.headers["Access-Control-Allow-Origin"] == "*"
        
        # 由于是流式响应，无法直接验证内容，但可以检查响应是否成功启动
        assert response.is_closed is False

    def test_generate_slides_xml_with_different_language(self, authenticated_user):
        """测试不同语言的XML幻灯片生成"""
        client = authenticated_user["client"]
        
        # 英文幻灯片
        slides_data_en = {
            "title": "Artificial Intelligence Overview",
            "outline": [
                "Introduction to AI concepts and history",
                "Core algorithms and applications of machine learning",
                "Breakthroughs in deep learning for image recognition"
            ],
            "language": "en-US",
            "tone": "professional"
        }
        
        response_en = client.post("/generate/slides", json=slides_data_en)
        assert response_en.status_code == 200
        
        # 中文幻灯片
        slides_data_zh = {
            "title": "人工智能概述",
            "outline": [
                "人工智能的基本概念和历史",
                "机器学习的核心算法和应用",
                "深度学习在图像识别中的突破"
            ],
            "language": "zh-CN",
            "tone": "professional"
        }
        
        response_zh = client.post("/generate/slides", json=slides_data_zh)
        assert response_zh.status_code == 200

    def test_generate_slides_xml_with_different_tones(self, authenticated_user):
        """测试不同语调的XML幻灯片生成"""
        client = authenticated_user["client"]
        
        tones = ["professional", "casual", "academic", "enthusiastic"]
        
        for tone in tones:
            slides_data = {
                "title": f"{tone.capitalize()} 风格演示",
                "outline": [
                    "主题介绍和背景",
                    "核心内容和分析",
                    "总结和展望"
                ],
                "language": "zh-CN",
                "tone": tone
            }
            
            response = client.post("/generate/slides", json=slides_data)
            assert response.status_code == 200, f"语调 {tone} 测试失败"

    def test_generate_slides_xml_with_complex_outline(self, authenticated_user):
        """测试复杂大纲的XML幻灯片生成"""
        client = authenticated_user["client"]
        
        slides_data = {
            "title": "区块链技术与应用",
            "outline": [
                "区块链的基本概念和工作原理",
                "区块链的核心特性：去中心化、不可篡改和透明性",
                "智能合约的概念和应用场景",
                "区块链在金融领域的应用：加密货币和支付系统",
                "区块链在供应链管理中的应用：溯源和防伪",
                "区块链在医疗健康领域的应用：数据安全和共享",
                "区块链技术面临的挑战：扩容性、能源消耗和监管",
                "区块链的未来发展趋势和潜在影响"
            ],
            "language": "zh-CN",
            "tone": "academic"
        }
        
        response = client.post("/generate/slides", json=slides_data)
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.slides
@pytest.mark.edge_cases
class TestSlidesGenerationEdgeCases:
    """XML幻灯片生成接口异常边界测试类 - 测试异常情况和边界条件"""

    def test_generate_slides_xml_missing_required_fields(self, authenticated_user):
        """测试缺少必填字段时的错误处理"""
        client = authenticated_user["client"]
        
        # 缺少title
        slides_data_no_title = {
            "outline": ["测试内容"],
            "language": "zh-CN"
        }
        
        response = client.post("/generate/slides", json=slides_data_no_title)
        assert response.status_code == 422
        
        # 缺少outline
        slides_data_no_outline = {
            "title": "测试标题",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/slides", json=slides_data_no_outline)
        assert response.status_code == 422
        
        # 缺少language
        slides_data_no_language = {
            "title": "测试标题",
            "outline": ["测试内容"]
        }
        
        response = client.post("/generate/slides", json=slides_data_no_language)
        assert response.status_code == 422

    def test_generate_slides_xml_invalid_outline_format(self, authenticated_user):
        """测试无效大纲格式的错误处理"""
        client = authenticated_user["client"]
        
        # outline不是数组
        slides_data_invalid_outline = {
            "title": "测试标题",
            "outline": "这不是一个数组",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/slides", json=slides_data_invalid_outline)
        assert response.status_code == 422

    def test_generate_slides_xml_empty_outline(self, authenticated_user):
        """测试空大纲的错误处理"""
        client = authenticated_user["client"]
        
        slides_data_empty_outline = {
            "title": "测试标题",
            "outline": [],
            "language": "zh-CN"
        }
        
        response = client.post("/generate/slides", json=slides_data_empty_outline)
        # 应该返回错误，因为大纲为空
        assert response.status_code in [400, 422]

    def test_generate_slides_xml_unauthorized(self, client: HTTPTestClient):
        """测试未认证时生成幻灯片"""
        slides_data = {
            "title": "未认证测试",
            "outline": ["测试内容"],
            "language": "zh-CN"
        }
        
        response = client.post("/generate/slides", json=slides_data)
        assert response.status_code in [401, 403] 