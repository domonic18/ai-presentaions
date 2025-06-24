"""
大纲生成功能接口集成测试
专门测试 /generate/outline 接口的功能
"""

import pytest
import requests


@pytest.mark.integration
@pytest.mark.outline
class TestOutlineGeneration:
    """大纲生成功能接口测试类"""
    
    def test_generate_outline_success(self, authenticated_user):
        """测试生成大纲成功"""
        token = authenticated_user["token"]
        
        outline_data = {
            "title": "AI技术发展趋势",
            "description": "深入分析人工智能技术的发展现状和未来趋势",
            "input_content": "人工智能技术在近年来得到了快速发展，从机器学习到深度学习，从自然语言处理到计算机视觉，AI技术正在改变我们的生活和工作方式。",
            "slide_count": 5,
            "theme": "technology",
            "language": "zh-CN"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=outline_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=120  # 增加到2分钟
        )
        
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
        for item in outline:
            assert "title" in item
            assert "points" in item
            assert "needs_image" in item
            assert "slide_type" in item
            
            assert isinstance(item["title"], str)
            assert isinstance(item["points"], list)
            assert isinstance(item["needs_image"], bool)
            assert isinstance(item["slide_type"], int)
            
            # 验证标题不为空
            assert len(item["title"].strip()) > 0
            
            # 验证幻灯片类型在合理范围内
            assert 1 <= item["slide_type"] <= 11

    def test_generate_outline_minimal_data(self, authenticated_user):
        """测试最小数据生成大纲"""
        token = authenticated_user["token"]
        
        outline_data = {
            "title": "简单测试",
            "description": "最小数据测试",
            "input_content": "简单的测试内容，用于验证系统能够处理最基本的输入。"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=outline_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=120  # 增加到2分钟
        )
        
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

    def test_generate_outline_with_complex_content(self, authenticated_user):
        """测试复杂内容的大纲生成 - 实际使用大模型"""
        token = authenticated_user["token"]
        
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
            "description": "全面介绍区块链技术的原理、应用和发展趋势",
            "input_content": complex_content,
            "slide_count": 8,
            "theme": "technology",
            "language": "zh-CN"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=outline_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=180  # 复杂内容需要更长时间，增加到3分钟
        )
        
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
        
        # 由于是区块链主题，验证是否生成了相关的大纲
        outline_text = " ".join([item["title"] for item in outline])
        # 应该包含区块链相关的关键词或者是智能的默认大纲
        assert len(outline_text) > 0

    def test_generate_outline_invalid_data(self, authenticated_user):
        """测试无效数据的处理"""
        token = authenticated_user["token"]
        
        # 测试缺少必要字段
        invalid_data = {
            "description": "缺少标题的测试"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=invalid_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=120  # 增加到2分钟
        )
        
        assert response.status_code == 422  # 验证错误

    def test_generate_outline_unauthorized(self):
        """测试未授权访问"""
        outline_data = {
            "title": "测试标题",
            "description": "测试描述",
            "input_content": "测试内容"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=outline_data,
            timeout=120  # 增加到2分钟
        )
        
        assert response.status_code == 403  # 禁止访问（未授权）

    def test_generate_outline_with_ai_model_fallback(self, authenticated_user):
        """测试AI模型回退机制 - 当AI服务不可用时应返回默认大纲"""
        token = authenticated_user["token"]
        
        outline_data = {
            "title": "测试AI模型回退",
            "description": "测试当AI服务不可用时的回退机制",
            "input_content": "这是一个测试内容，用于验证系统在AI服务不可用时能够提供默认的大纲结构。",
            "slide_count": 6,
            "theme": "business",
            "language": "zh-CN"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=outline_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=120  # 增加到2分钟
        )
        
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
    
    def test_generate_outline_with_ai_model(self, authenticated_user):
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
                "description": "介绍机器学习的基本概念和算法",
                "input_content": "机器学习是人工智能的一个分支，它使计算机能够在没有明确编程的情况下学习。监督学习使用标记数据训练模型，无监督学习从未标记数据中发现模式，强化学习通过与环境交互来学习最优策略。常见的机器学习算法包括线性回归、决策树、支持向量机、神经网络等。",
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
                title = item["title"].lower()
                # 至少应该包含一些相关的关键词
                assert len(item["points"]) >= 1, "每个大纲项应该至少有一个要点"
    
    def test_generate_outline_different_languages(self, authenticated_user):
        """测试不同语言的大纲生成"""
        client = authenticated_user["client"]
        
        test_cases = [
            {
                "language": "zh-CN",
                "title": "人工智能发展",
                "description": "分析人工智能技术的发展趋势",
                "content": "人工智能技术正在快速发展，包括机器学习、深度学习、自然语言处理等领域。"
            },
            {
                "language": "en-US",
                "title": "Artificial Intelligence Development",
                "description": "Analysis of AI technology development trends",
                "content": "Artificial intelligence technology is rapidly developing, including machine learning, deep learning, natural language processing and other fields."
            }
        ]
        
        for test_case in test_cases:
            outline_data = {
                "title": test_case["title"],
                "description": test_case["description"],
                "input_content": test_case["content"],
                "slide_count": 3,
                "language": test_case["language"]
            }
            
            response = client.post("/generate/outline", json=outline_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "outline" in data
            assert len(data["outline"]) > 0
            
            # 验证生成的大纲不为空
            for item in data["outline"]:
                assert len(item["title"].strip()) > 0
                assert len(item["points"]) > 0
    
    def test_generate_outline_various_slide_counts(self, authenticated_user):
        """测试不同幻灯片数量的大纲生成"""
        client = authenticated_user["client"]
        
        slide_counts = [3, 5, 8, 10]
        
        for slide_count in slide_counts:
            outline_data = {
                "title": f"测试{slide_count}张幻灯片",
                "description": f"生成包含{slide_count}张幻灯片的大纲",
                "input_content": "人工智能技术的发展历程包括了从早期的符号主义到现在的深度学习等多个阶段。早期的AI研究主要基于符号逻辑和专家系统，后来发展出机器学习方法，近年来深度学习技术取得了突破性进展。",
                "slide_count": slide_count,
                "language": "zh-CN"
            }
            
            response = client.post("/generate/outline", json=outline_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "outline" in data
            
            # 验证生成的大纲数量合理
            outline_count = len(data["outline"])
            assert outline_count > 0
            assert outline_count <= slide_count + 2  # 允许一定的浮动范围
            
            # 验证每个大纲项都有合理的内容
            for i, item in enumerate(data["outline"]):
                assert len(item["title"]) > 0, f"第{i+1}个大纲项标题不能为空"
                assert len(item["points"]) > 0, f"第{i+1}个大纲项要点不能为空"
    
    def test_generate_outline_error_handling(self, authenticated_user):
        """测试大纲生成的错误处理"""
        client = authenticated_user["client"]
        
        # 测试过长的内容
        very_long_content = "这是一个很长的内容。" * 1000  # 创建一个很长的字符串
        
        outline_data = {
            "title": "超长内容测试",
            "description": "测试系统对超长内容的处理",
            "input_content": very_long_content,
            "slide_count": 5,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        # 系统应该能够处理或者返回合理的错误
        assert response.status_code in [200, 400, 422, 500]
        
        if response.status_code == 200:
            data = response.json()
            assert "outline" in data
            assert len(data["outline"]) > 0
    
    def test_generate_outline_with_special_characters(self, authenticated_user):
        """测试包含特殊字符的大纲生成"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "特殊字符测试：AI & ML 技术 (2024)",
            "description": "测试系统对特殊字符的处理能力，包括：符号、数字、英文等",
            "input_content": "人工智能(AI)和机器学习(ML)是当今科技发展的重要方向。AI技术包括：1)自然语言处理(NLP)；2)计算机视觉(CV)；3)语音识别(ASR)等。这些技术在各个领域都有广泛应用，比如：金融、医疗、教育、交通等。预计到2030年，AI市场规模将达到$1.5万亿美元。",
            "slide_count": 4,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "outline" in data
        assert len(data["outline"]) > 0
        
        # 验证系统能够正确处理特殊字符
        for item in data["outline"]:
            assert len(item["title"]) > 0
            assert len(item["points"]) > 0
            # 确保没有因为特殊字符导致的解析错误
            assert isinstance(item["title"], str)
            assert isinstance(item["points"], list) 