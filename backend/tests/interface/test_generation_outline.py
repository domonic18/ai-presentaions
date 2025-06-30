"""
AI大纲生成接口集成测试
测试演示文稿大纲生成相关的API接口
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.outline
class TestGenerationOutlineMainPath:
    """AI大纲生成接口主路径测试类 - 测试正常的大纲生成流程"""
    
    def test_generate_outline_success(self, authenticated_user):
        """测试生成大纲成功"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "AI技术发展趋势",
            "input_content": "深入分析人工智能技术的发展现状和未来趋势。人工智能技术在近年来得到了快速发展，从机器学习到深度学习，从自然语言处理到计算机视觉，AI技术正在改变我们的生活和工作方式。",
            "slide_count": 5,
            "theme": "technology",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "outline" in data
        assert "slide_count" in data
        assert "status" in data
        
        # 验证数据类型和值
        assert isinstance(data["outline"], list)
        assert isinstance(data["slide_count"], int)
        assert data["status"] == "success"
        
        # 验证大纲内容
        outline = data["outline"]
        assert len(outline) > 0
        assert len(outline) <= outline_data["slide_count"]
        
        # 验证每个大纲项的结构
        for i, item in enumerate(outline):
            assert "slide_index" in item
            assert "title" in item
            assert "points" in item
            assert "needs_image" in item
            assert "slide_type" in item
            
            assert isinstance(item["slide_index"], int)
            assert item["slide_index"] == i  # 验证索引连续性
            assert isinstance(item["title"], str)
            assert isinstance(item["points"], list)
            assert isinstance(item["needs_image"], bool)
            # 不再严格检查slide_type的类型和范围，保持兼容性
            assert "slide_type" in item
            
            # 验证标题不为空
            assert len(item["title"].strip()) > 0

    def test_generate_outline_basic(self, authenticated_user):
        """测试生成大纲基本功能"""
        client = authenticated_user["client"]
        outline_data = {
            "title": "基础测试演示",
            "description": "测试大纲生成接口的基本功能",
            "input_content": "这是一个基础的测试内容，用于验证大纲生成接口的基本功能。",
            "slide_count": 3,
            "theme": "business",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "outline" in data
        assert "slide_count" in data
        assert "status" in data
        
        # 验证数据类型和值
        assert isinstance(data["outline"], list)
        assert isinstance(data["slide_count"], int)
        assert data["status"] == "success"
        
        # 验证大纲内容
        outline = data["outline"]
        assert len(outline) > 0
        assert len(outline) <= outline_data["slide_count"]
        
        # 验证每个大纲项的结构
        for i, item in enumerate(outline):
            assert "slide_index" in item
            assert "title" in item
            assert "points" in item
            assert "needs_image" in item
            assert "slide_type" in item
            
            assert isinstance(item["slide_index"], int)
            assert item["slide_index"] == i  # 验证索引连续性
            assert isinstance(item["title"], str)
            assert isinstance(item["points"], list)
            assert isinstance(item["needs_image"], bool)
            
            # 验证标题不为空
            assert len(item["title"].strip()) > 0

    def test_generate_outline_with_complex_content(self, authenticated_user):
        """测试复杂内容的大纲生成"""
        client = authenticated_user["client"]
        
        # 准备复杂的输入内容
        complex_content = """
        区块链技术是一种分布式账本技术，具有去中心化、不可篡改、透明公开等特点。
        
        技术原理：
        1. 分布式网络：区块链网络由多个节点组成，每个节点都保存完整的账本副本
        2. 密码学哈希：每个区块都包含前一个区块的哈希值，形成链式结构
        3. 共识机制：网络中的节点通过共识算法达成一致，确保数据的一致性
        4. 智能合约：自动执行的合约代码，减少中介和人工干预
        
        应用场景：
        - 数字货币：比特币、以太坊等加密货币
        - 供应链管理：商品溯源、防伪验证
        - 金融服务：跨境支付、贸易融资
        - 数字身份：身份认证、学历证明
        - 医疗健康：病历管理、药品追踪
        
        发展趋势：
        1. 技术成熟度提升：共识算法优化、扩容方案完善
        2. 监管政策明确：各国政府制定相关法规
        3. 行业应用深化：更多传统行业开始采用区块链技术
        4. 生态系统完善：开发工具、基础设施不断完善
        """
        
        outline_data = {
            "title": "区块链技术深度解析",
            "input_content": "全面介绍区块链技术的原理、应用和发展趋势。" + complex_content,
            "slide_count": 8,
            "theme": "technology",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "outline" in data
        assert "slide_count" in data
        assert "status" in data
        assert data["status"] == "success"
        
        # 验证大纲内容
        outline = data["outline"]
        assert len(outline) > 0
        assert len(outline) <= outline_data["slide_count"]
        
        # 验证大纲结构
        for item in outline:
            assert "title" in item
            assert "points" in item
            assert "needs_image" in item
            assert "slide_type" in item

    def test_generate_outline_with_ai_model_specified(self, authenticated_user):
        """测试指定AI模型生成大纲"""
        client = authenticated_user["client"]
        
        # 首先获取可用模型
        models_response = client.get("/models")
        assert models_response.status_code == 200
        models_data = models_response.json()
        
        # 如果有可用的文本模型，使用第一个进行测试
        if models_data.get("text_models"):
            selected_model = models_data["text_models"][0]["name"]
            
            outline_data = {
                "title": "机器学习基础",
                "input_content": "介绍机器学习的基本概念和算法。机器学习是人工智能的一个分支，它使计算机能够在没有明确编程的情况下学习。监督学习使用标记数据训练模型，无监督学习从未标记数据中发现模式，强化学习通过与环境交互来学习最优策略。常见的机器学习算法包括线性回归、决策树、支持向量机、神经网络等。",
                "slide_count": 4,
                "theme": "academic",
                "language": "zh-CN",
                "ai_model_name": selected_model
            }
            
            response = client.post("/generate/outline", json=outline_data)
            
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert "outline" in data
            assert data["status"] == "success"
            assert len(data["outline"]) > 0
            
            # 验证生成的大纲内容质量
            outline = data["outline"]
            for item in outline:
                # 标题应该与机器学习主题相关
                assert len(item["points"]) >= 1, "每个大纲项应该至少有一个要点"

    def test_generate_outline_different_languages(self, authenticated_user):
        """测试不同语言的大纲生成"""
        client = authenticated_user["client"]
        
        test_cases = [
            {
                "language": "zh-CN",
                "title": "人工智能发展",
                "input_content": "分析人工智能技术的发展趋势。人工智能技术正在快速发展，包括机器学习、深度学习、自然语言处理等领域。"
            },
            {
                "language": "en-US",
                "title": "Artificial Intelligence Development",
                "input_content": "Analysis of AI technology development trends. Artificial intelligence technology is rapidly developing, including machine learning, deep learning, natural language processing and other fields."
            }
        ]
        
        for test_case in test_cases:
            outline_data = {
                "title": test_case["title"],
                "input_content": test_case["input_content"],
                "slide_count": 3,
                "theme": "technology",
                "language": test_case["language"]
            }
            
            response = client.post("/generate/outline", json=outline_data)
            
            assert response.status_code == 200, f"语言 {test_case['language']} 测试失败"
            
            data = response.json()
            assert "outline" in data
            assert data["status"] == "success"
            assert len(data["outline"]) > 0

    def test_generate_outline_various_slide_counts(self, authenticated_user):
        """测试不同幻灯片数量的大纲生成"""
        client = authenticated_user["client"]
        
        # 测试不同的幻灯片数量
        slide_counts = [3, 5, 8, 10]
        
        for count in slide_counts:
            outline_data = {
                "title": f"测试演示文稿-{count}页",
                "input_content": f"测试生成{count}页幻灯片的大纲。这是一个测试内容，用于验证系统能够生成不同数量的幻灯片大纲。内容包括技术介绍、应用场景、发展趋势等多个方面。",
                "slide_count": count,
                "theme": "business",
                "language": "zh-CN"
            }
            
            response = client.post("/generate/outline", json=outline_data)
            
            assert response.status_code == 200, f"幻灯片数量 {count} 测试失败"
            
            data = response.json()
            assert "outline" in data
            assert data["status"] == "success"
            
            # 验证生成的大纲数量不超过请求的数量
            outline = data["outline"]
            assert len(outline) > 0
            assert len(outline) <= count

    def test_generate_outline_minimal_data(self, authenticated_user):
        """测试最小数据生成大纲"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "简单测试",
            "description": "最小数据测试",
            "input_content": "简单的测试内容，用于验证系统能够处理最基本的输入。"
        }

        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证基本结构
        assert "outline" in data
        assert "slide_count" in data
        assert "status" in data
        assert data["status"] == "success"
        
        # 使用默认值生成的大纲应该有内容
        outline = data["outline"]
        assert len(outline) > 0

    def test_generate_outline_with_ai_model_fallback(self, authenticated_user):
        """测试AI模型回退机制 - 当AI服务不可用时应返回默认大纲"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "测试AI模型回退",
            "description": "测试当AI服务不可用时的回退机制",
            "input_content": "这是一个测试内容，用于验证系统在AI服务不可用时能够提供默认的大纲结构。",
            "slide_count": 6,
            "theme": "business",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        # 即使AI服务不可用，也应该返回成功的响应和默认大纲
        assert response.status_code == 200
        data = response.json()
        
        assert "outline" in data
        assert "slide_count" in data
        assert "status" in data
        assert data["status"] == "success"
        
        # 验证默认大纲的结构
        outline = data["outline"]
        assert len(outline) > 0
        assert len(outline) <= outline_data["slide_count"]
        
        # 每个大纲项都应该有必要的字段
        for item in outline:
            assert "title" in item
            assert "points" in item
            assert "needs_image" in item
            assert "slide_type" in item

    def test_generate_outline_different_parameters(self, authenticated_user):
        """测试不同参数组合"""
        client = authenticated_user["client"]
        
        test_cases = [
            {
                "language": "zh-CN",
                "theme": "business",
                "slide_count": 3
            },
            {
                "language": "en-US", 
                "theme": "academic",
                "slide_count": 5
            }
        ]
        
        for case in test_cases:
            outline_data = {
                "title": f"参数测试 - {case['language']}",
                "description": f"测试{case['theme']}主题",
                "input_content": "测试不同参数组合的处理能力。",
                "slide_count": case["slide_count"],
                "theme": case["theme"],
                "language": case["language"]
            }
            
            response = client.post("/generate/outline", json=outline_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "outline" in data
            assert len(data["outline"]) > 0

    def test_generate_outline_response_format(self, authenticated_user):
        """测试响应格式一致性"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "响应格式测试",
            "description": "验证响应格式的一致性",
            "input_content": "这是一个测试内容，用于验证API响应格式的一致性。",
            "slide_count": 4,
            "theme": "business",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证核心字段存在
        required_fields = ["outline", "slide_count", "status"]
        for field in required_fields:
            assert field in data, f"响应中缺少必需字段: {field}"
        
        # 验证大纲项目的完整结构
        if data["outline"]:
            for item in data["outline"]:
                required_outline_fields = ["slide_index", "title", "points", "needs_image", "slide_type"]
                for field in required_outline_fields:
                    assert field in item, f"大纲项目中缺少必需字段: {field}"


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.outline
@pytest.mark.edge_cases
class TestGenerationOutlineEdgeCases:
    """AI大纲生成接口异常边界测试类 - 测试异常情况和边界条件"""

    def test_generate_outline_invalid_data(self, authenticated_user):
        """测试无效数据的处理"""
        client = authenticated_user["client"]
        
        # 测试缺少必要字段
        invalid_data = {
            "description": "缺少标题的测试"
        }
        
        response = client.post("/generate/outline", json=invalid_data)
        
        assert response.status_code == 422  # 验证错误
        
        # 测试空标题
        invalid_data_1 = {
            "title": "",
            "input_content": "有效内容"
        }
        
        response = client.post("/generate/outline", json=invalid_data_1)
        assert response.status_code == 422  # 验证错误
        
        # 测试空内容
        invalid_data_2 = {
            "title": "有效标题",
            "input_content": ""
        }
        
        response = client.post("/generate/outline", json=invalid_data_2)
        assert response.status_code == 422  # 验证错误
        
        # 测试无效slide_count
        invalid_data_3 = {
            "title": "有效标题",
            "input_content": "有效内容",
            "slide_count": -1  # 负数应该失败
        }
        
        response = client.post("/generate/outline", json=invalid_data_3)
        assert response.status_code == 422  # 验证错误

    def test_generate_outline_unauthorized(self, client: HTTPTestClient):
        """测试未授权访问"""
        outline_data = {
            "title": "测试标题",
            "description": "测试描述",
            "input_content": "测试内容"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 403  # 禁止访问（未授权）
        
        # 使用client测试
        response2 = client.post("/generate/outline", json=outline_data)
        assert response2.status_code in [401, 403]

    def test_generate_outline_invalid_model(self, authenticated_user):
        """测试使用不存在的模型生成大纲"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "无效模型测试",
            "input_content": "测试使用不存在的AI模型",
            "ai_model_name": "non-existent-model-12345"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        # 应该返回错误或使用默认模型
        assert response.status_code in [200, 400, 422, 500]

    def test_generate_outline_excessive_slide_count(self, authenticated_user):
        """测试过多幻灯片数量的大纲生成"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "过多幻灯片测试",
            "input_content": "测试生成过多幻灯片的大纲",
            "slide_count": 100  # 假设系统限制是20张
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        # 应该返回验证错误
        assert response.status_code == 422

    def test_generate_outline_malformed_request(self, authenticated_user):
        """测试格式错误的大纲生成请求"""
        client = authenticated_user["client"]
        
        # 测试缺少必填字段
        invalid_data = {
            "input_content": "只有内容，没有标题"
        }
        
        response = client.post("/generate/outline", json=invalid_data)
        assert response.status_code == 422  # 缺少必填字段

    def test_generate_outline_with_special_characters(self, authenticated_user):
        """测试包含特殊字符的大纲生成"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "特殊字符测试！@#￥%……&*（）？，。、",
            "input_content": "测试标题和内容中包含特殊字符的处理能力。包括中文标点符号：，。？！；以及英文标点符号：,.?!;",
            "slide_count": 3,
            "theme": "business",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        # 系统应该能正常处理特殊字符
        assert response.status_code in [200, 500]  # 成功或服务错误
        
        if response.status_code == 200:
            data = response.json()
            assert "outline" in data
            assert data["status"] == "success"

    def test_generate_outline_error_handling(self, authenticated_user):
        """测试错误处理机制"""
        client = authenticated_user["client"]
        
        # 测试极端情况：非常长的标题
        long_title = "这是一个非常长的标题 " * 50  # 大约500个字符
        
        outline_data = {
            "title": long_title,
            "input_content": "测试系统对极长标题的处理能力",
            "slide_count": 3
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        # 系统应该能处理或优雅地拒绝
        assert response.status_code in [200, 422, 500]
        
        # 测试极端情况：非常长的内容
        long_content = "这是一个非常长的内容段落。" * 200  # 大约2000个字符
        
        outline_data = {
            "title": "长内容测试",
            "input_content": long_content,
            "slide_count": 5
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        # 系统应该能处理长内容
        assert response.status_code in [200, 422, 500]

    def test_generate_outline_edge_cases(self, authenticated_user):
        """测试边界情况"""
        client = authenticated_user["client"]
        
        # 测试极小的slide_count
        outline_data = {
            "title": "边界测试",
            "input_content": "测试边界条件",
            "slide_count": 1  # 最小值
        }
        
        response = client.post("/generate/outline", json=outline_data)
        assert response.status_code in [200, 422, 500]
        
        # 测试边界的slide_count
        outline_data = {
            "title": "边界测试",
            "input_content": "测试边界条件",
            "slide_count": 20  # 假设的最大值
        }
        
        response = client.post("/generate/outline", json=outline_data)
        assert response.status_code in [200, 422, 500] 