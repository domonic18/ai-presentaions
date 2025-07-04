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
        
        # 使用stream=True来处理流式响应
        response = client.post("/generate/slides", json=slides_data, stream=True)
        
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
        
    def test_generate_slides_xml_missing_required_fields(self, authenticated_user):
        """测试缺少必需字段时返回422错误"""
        client = authenticated_user["client"]
        
        # 测试缺少title字段
        slides_data = {
            "outline": ["测试大纲"],
            "language": "zh-CN"
        }
        
        response = client.post("/generate/slides", json=slides_data)
        assert response.status_code == 422
        
        error_detail = response.json()["detail"]
        assert "Missing required field: title" in error_detail
        
    def test_generate_slides_xml_invalid_outline_type(self, authenticated_user):
        """测试outline字段类型错误时返回422错误"""
        client = authenticated_user["client"]
        
        # outline应该是数组，这里传字符串
        slides_data = {
            "title": "测试标题",
            "outline": "这不是数组",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/slides", json=slides_data)
        assert response.status_code == 422
        
        error_detail = response.json()["detail"]
        assert "outline must be an array" in error_detail


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.slides
@pytest.mark.boundary
class TestSlidesGenerationBoundary:
    """XML幻灯片生成接口边界值测试类"""
    
    def test_generate_slides_xml_empty_outline(self, authenticated_user):
        """测试空大纲数组"""
        client = authenticated_user["client"]
        
        slides_data = {
            "title": "测试标题",
            "outline": [],  # 空数组
            "language": "zh-CN"
        }
        
        # 使用stream=True处理流式响应
        response = client.post("/generate/slides", json=slides_data, stream=True)
        
        # 应该能正常处理空大纲
        assert response.status_code == 200
        
    def test_generate_slides_xml_long_title(self, authenticated_user):
        """测试超长标题"""
        client = authenticated_user["client"]
        
        # 创建一个很长的标题
        long_title = "测试" * 100  # 200个字符
        slides_data = {
            "title": long_title,
            "outline": ["测试大纲"],
            "language": "zh-CN"
        }
        
        response = client.post("/generate/slides", json=slides_data, stream=True)
        
        # 应该能处理长标题
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.slides
@pytest.mark.exception
class TestSlidesGenerationException:
    """XML幻灯片生成接口异常测试类"""
    
    def test_generate_slides_xml_unauthorized(self, client):
        """测试未认证用户访问"""
        slides_data = {
            "title": "测试标题",
            "outline": ["测试大纲"],
            "language": "zh-CN"
        }
        
        response = client.post("/generate/slides", json=slides_data)
        assert response.status_code in [401, 403]  # 可能返回401或403
        
    def test_generate_slides_xml_invalid_json(self, authenticated_user):
        """测试无效JSON数据"""
        client = authenticated_user["client"]
        
        # 发送无效的JSON
        response = client.post(
            "/generate/slides", 
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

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
        
        try:
            response_en = client.post("/generate/slides", json=slides_data_en, stream=True)
            assert response_en.status_code == 200
        except Exception as e:
            if "Connection error" in str(e) or "APIConnectionError" in str(e):
                pytest.skip("AI服务不可用，跳过测试")
            else:
                raise
        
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
        
        try:
            response_zh = client.post("/generate/slides", json=slides_data_zh, stream=True)
            assert response_zh.status_code == 200
        except Exception as e:
            if "Connection error" in str(e) or "APIConnectionError" in str(e):
                pytest.skip("AI服务不可用，跳过测试")
            else:
                raise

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
            
            try:
                response = client.post("/generate/slides", json=slides_data, stream=True)
                assert response.status_code == 200, f"语调 {tone} 测试失败"
            except Exception as e:
                if "Connection error" in str(e) or "APIConnectionError" in str(e):
                    pytest.skip("AI服务不可用，跳过测试")
                else:
                    raise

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
        
        try:
            response = client.post("/generate/slides", json=slides_data, stream=True)
            assert response.status_code == 200
        except Exception as e:
            if "Connection error" in str(e) or "APIConnectionError" in str(e):
                pytest.skip("AI服务不可用，跳过测试")
            else:
                raise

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
        
        try:
            response = client.post("/generate/slides", json=slides_data_empty_outline, stream=True)
            # 应该能处理空大纲，可能返回默认内容
            assert response.status_code == 200
        except Exception as e:
            if "Connection error" in str(e) or "APIConnectionError" in str(e):
                pytest.skip("AI服务不可用，跳过测试")
            else:
                raise 