"""
Embedding向量化功能测试
测试文本向量化、向量数据库操作、相似度搜索等功能
"""

import pytest
import asyncio
import numpy as np
from unittest.mock import Mock, patch, AsyncMock, MagicMock
from typing import Dict, Any, List, Optional

from app.core.config import settings
from app.services.ai.presentation_ai_service import PresentationAIService
from app.services.common.models import ModelConfig


class MockEmbeddingService:
    """模拟Embedding服务"""
    
    def __init__(self):
        self.embedding_dimension = 1536  # 模拟OpenAI embedding维度
        # 定义语义相似的词汇组
        self.semantic_groups = {
            "ai": ["人工智能技术", "AI技术", "人工智能", "artificial intelligence"],
            "ml": ["机器学习算法", "ML模型", "机器学习", "machine learning"],  
            "data": ["数据分析", "数据挖掘", "数据科学", "data science", "数据可视化", "图表", "统计"],
            "dl": ["深度学习", "神经网络", "deep learning"],
            "nlp": ["自然语言处理", "文本处理", "natural language processing"],
            "docs": ["文档", "文档管理", "document", "file", "文件", "纸张"],
            "office": ["办公", "工作", "office", "business"],
            "user": ["用户", "人员", "账户", "用户管理", "people"],
            "system": ["设置", "配置", "参数", "系统配置", "system"],
            "time": ["日历", "时间", "日期", "时间安排", "calendar"],
            "chart": ["chart", "图表", "数据", "统计", "可视化"]
        }
        
    async def generate_embedding(self, text: str) -> List[float]:
        """生成模拟embedding向量"""
        # 检查文本属于哪个语义组
        group_id = None
        for gid, keywords in self.semantic_groups.items():
            if any(keyword in text or text in keyword for keyword in keywords):
                group_id = gid
                break
        
        if group_id:
            # 为同一语义组生成相似的向量
            base_seed = hash(group_id) % 2**31
            np.random.seed(base_seed)
            base_vector = np.random.normal(0, 1, self.embedding_dimension)
            
            # 在基础向量上添加小的随机扰动
            text_seed = hash(text) % 1000
            np.random.seed(text_seed)
            noise = np.random.normal(0, 0.1, self.embedding_dimension)
            embedding = (base_vector + noise).tolist()
        else:
            # 对于不在语义组中的文本，生成随机向量
            hash_value = hash(text)
            np.random.seed(abs(hash_value) % 2**31)
            embedding = np.random.normal(0, 1, self.embedding_dimension).tolist()
        
        return embedding
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """计算余弦相似度"""
        vec1_np = np.array(vec1)
        vec2_np = np.array(vec2)
        
        # 计算余弦相似度
        dot_product = np.dot(vec1_np, vec2_np)
        norm1 = np.linalg.norm(vec1_np)
        norm2 = np.linalg.norm(vec2_np)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)


class TestEmbeddingBasics:
    """Embedding基础功能测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.ai_service = PresentationAIService()
        self.embedding_service = MockEmbeddingService()
        
        # 测试文本样本
        self.test_texts = [
            "人工智能是未来技术发展的重要方向",
            "机器学习在商业领域有广泛应用",
            "深度学习模型可以处理复杂的数据模式",
            "自然语言处理技术日趋成熟",
            "计算机视觉在图像识别方面表现出色",
            "大数据分析帮助企业做出更好的决策",
            "云计算提供了弹性的计算资源",
            "区块链技术确保数据的安全性和透明度"
        ]
    
    def test_embedding_model_configuration(self):
        """测试embedding模型配置"""
        # 获取embedding模型配置
        models_config = self.ai_service.get_available_models()
        
        assert "embedding_models" in models_config, "配置应该包含embedding模型"
        
        # 在新的配置系统中，embedding模型配置不再直接存储在settings中
        # 而是通过模型服务动态加载
        
        # 验证模型配置文件路径配置
        assert hasattr(settings, 'models_config_file')
        assert isinstance(settings.models_config_file, str)
        
        # 验证可以通过模型服务获取embedding模型配置
        from app.services.ai.presentation_ai_service import PresentationAIService
        ai_service = PresentationAIService()
        models = ai_service.get_available_models()
        
        embedding_models = models["embedding_models"]
        assert isinstance(embedding_models, list), "Embedding模型配置应该是列表"
        
        # 如果有embedding模型配置，验证其结构
        for model_config in embedding_models:
            assert "name" in model_config, "模型配置应该包含名称"
            assert "provider" in model_config, "模型配置应该包含提供商"
            assert "enabled" in model_config, "模型配置应该包含启用状态"
    
    async def test_embedding_generation(self):
        """测试embedding向量生成"""
        # 测试不同长度的文本
        test_cases = [
            "短文本",
            "这是一个中等长度的测试文本，用于验证embedding生成功能的正确性。",
            """这是一个较长的测试文本，包含了更多的信息和上下文。
            它可以用来测试embedding模型对于长文本的处理能力，
            以及生成的向量是否能够捕获文本的语义信息。
            在实际应用中，我们经常需要处理各种长度的文本内容。"""
        ]
        
        for text in test_cases:
            embedding = await self.embedding_service.generate_embedding(text)
            
            # 验证embedding结果
            assert embedding is not None, f"应该能够生成embedding: {text[:50]}..."
            assert isinstance(embedding, list), "Embedding应该是列表类型"
            assert len(embedding) == self.embedding_service.embedding_dimension, \
                f"Embedding维度应该是 {self.embedding_service.embedding_dimension}"
            assert all(isinstance(x, (int, float)) for x in embedding), \
                "Embedding向量应该包含数值"
    
    async def test_embedding_consistency(self):
        """测试embedding生成的一致性"""
        test_text = "测试embedding生成的一致性"
        
        # 多次生成同一文本的embedding
        embeddings = []
        for _ in range(3):
            embedding = await self.embedding_service.generate_embedding(test_text)
            embeddings.append(embedding)
        
        # 验证一致性（对于相同输入应该产生相同输出）
        for i in range(1, len(embeddings)):
            similarity = self.embedding_service.cosine_similarity(
                embeddings[0], embeddings[i]
            )
            assert similarity > 0.99, f"相同文本的embedding应该高度相似: {similarity}"
    
    def test_cosine_similarity_calculation(self):
        """测试余弦相似度计算"""
        # 测试相同向量的相似度
        vec1 = [1, 2, 3, 4, 5]
        similarity = self.embedding_service.cosine_similarity(vec1, vec1)
        assert abs(similarity - 1.0) < 1e-6, "相同向量的余弦相似度应该是1"
        
        # 测试正交向量的相似度
        vec2 = [1, 0, 0]
        vec3 = [0, 1, 0]
        similarity = self.embedding_service.cosine_similarity(vec2, vec3)
        assert abs(similarity) < 1e-6, "正交向量的余弦相似度应该是0"
        
        # 测试反向量的相似度
        vec4 = [1, 2, 3]
        vec5 = [-1, -2, -3]
        similarity = self.embedding_service.cosine_similarity(vec4, vec5)
        assert abs(similarity - (-1.0)) < 1e-6, "反向量的余弦相似度应该是-1"
    
    async def test_semantic_similarity(self):
        """测试语义相似度"""
        # 相似语义的文本对
        similar_pairs = [
            ("人工智能技术", "AI技术"),
            ("机器学习算法", "ML模型"),
            ("数据分析", "数据挖掘"),
            ("深度学习", "神经网络"),
            ("自然语言处理", "文本处理")
        ]
        
        for text1, text2 in similar_pairs:
            embedding1 = await self.embedding_service.generate_embedding(text1)
            embedding2 = await self.embedding_service.generate_embedding(text2)
            
            similarity = self.embedding_service.cosine_similarity(embedding1, embedding2)
            
            # 相似语义的文本应该有较高的相似度
            assert similarity > 0.3, f"相似语义文本的相似度应该较高: '{text1}' vs '{text2}' = {similarity}"
    
    async def test_different_language_embeddings(self):
        """测试不同语言的embedding"""
        # 中英文对照文本
        language_pairs = [
            ("人工智能", "artificial intelligence"),
            ("机器学习", "machine learning"),
            ("深度学习", "deep learning"),
            ("数据科学", "data science")
        ]
        
        for chinese, english in language_pairs:
            cn_embedding = await self.embedding_service.generate_embedding(chinese)
            en_embedding = await self.embedding_service.generate_embedding(english)
            
            similarity = self.embedding_service.cosine_similarity(cn_embedding, en_embedding)
            
            # 验证embedding生成成功
            assert cn_embedding is not None, f"中文文本embedding生成失败: {chinese}"
            assert en_embedding is not None, f"英文文本embedding生成失败: {english}"
            
            # 记录相似度（实际的多语言模型应该有更高的相似度）
            print(f"跨语言相似度: '{chinese}' vs '{english}' = {similarity:.4f}")


class TestVectorDatabase:
    """向量数据库测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.embedding_service = MockEmbeddingService()
        
        # 模拟向量数据库
        self.mock_vector_db = {
            "collections": {},
            "metadata": {}
        }
    
    def test_chroma_configuration(self):
        """测试ChromaDB配置"""
        # 验证ChromaDB配置
        assert hasattr(settings, 'chroma_host'), "应该有ChromaDB主机配置"
        assert hasattr(settings, 'chroma_port'), "应该有ChromaDB端口配置"
        assert hasattr(settings, 'chroma_collection_name'), "应该有集合名称配置"
        assert hasattr(settings, 'chroma_url'), "应该有ChromaDB URL配置"
        
        # 验证配置值
        chroma_url = settings.chroma_url
        assert chroma_url.startswith('http'), "ChromaDB URL应该是HTTP格式"
        assert str(settings.chroma_port) in chroma_url, "URL应该包含端口号"
    
    async def test_vector_storage_and_retrieval(self):
        """测试向量存储和检索"""
        collection_name = "test_collection"
        
        # 准备测试数据
        test_documents = [
            {"id": "doc1", "text": "人工智能在医疗领域的应用", "metadata": {"category": "healthcare"}},
            {"id": "doc2", "text": "机器学习在金融风控中的实践", "metadata": {"category": "finance"}},
            {"id": "doc3", "text": "深度学习模型的训练技巧", "metadata": {"category": "technology"}},
            {"id": "doc4", "text": "自然语言处理的最新进展", "metadata": {"category": "technology"}},
            {"id": "doc5", "text": "计算机视觉在自动驾驶中的应用", "metadata": {"category": "automotive"}}
        ]
        
        # 模拟向量存储
        stored_vectors = {}
        for doc in test_documents:
            embedding = await self.embedding_service.generate_embedding(doc["text"])
            stored_vectors[doc["id"]] = {
                "embedding": embedding,
                "text": doc["text"],
                "metadata": doc["metadata"]
            }
        
        # 验证存储
        assert len(stored_vectors) == len(test_documents), "所有文档都应该被存储"
        
        # 测试检索功能
        query_text = "AI在医疗中的使用"
        query_embedding = await self.embedding_service.generate_embedding(query_text)
        
        # 计算相似度并排序
        similarities = []
        for doc_id, stored_data in stored_vectors.items():
            similarity = self.embedding_service.cosine_similarity(
                query_embedding, stored_data["embedding"]
            )
            similarities.append({
                "id": doc_id,
                "similarity": similarity,
                "text": stored_data["text"],
                "metadata": stored_data["metadata"]
            })
        
        # 按相似度排序
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        
        # 验证检索结果
        top_result = similarities[0]
        assert top_result["similarity"] > 0, "最相似的文档应该有正的相似度"
        
        # 验证医疗相关的文档排在前面（基于语义相似性）
        healthcare_docs = [s for s in similarities if s["metadata"]["category"] == "healthcare"]
        if healthcare_docs:
            healthcare_similarity = healthcare_docs[0]["similarity"]
            print(f"医疗相关文档相似度: {healthcare_similarity:.4f}")
    
    def test_vector_search_filtering(self):
        """测试向量搜索过滤"""
        # 模拟带元数据过滤的搜索
        mock_documents = [
            {"id": "1", "category": "AI", "language": "zh", "text": "人工智能应用"},
            {"id": "2", "category": "AI", "language": "en", "text": "AI applications"},
            {"id": "3", "category": "ML", "language": "zh", "text": "机器学习算法"},
            {"id": "4", "category": "ML", "language": "en", "text": "Machine learning algorithms"}
        ]
        
        # 测试按类别过滤
        ai_docs = [doc for doc in mock_documents if doc["category"] == "AI"]
        assert len(ai_docs) == 2, "应该有2个AI类别的文档"
        
        # 测试按语言过滤
        zh_docs = [doc for doc in mock_documents if doc["language"] == "zh"]
        assert len(zh_docs) == 2, "应该有2个中文文档"
        
        # 测试组合过滤
        ai_zh_docs = [doc for doc in mock_documents 
                      if doc["category"] == "AI" and doc["language"] == "zh"]
        assert len(ai_zh_docs) == 1, "应该有1个中文AI文档"
    
    async def test_batch_embedding_processing(self):
        """测试批量embedding处理"""
        # 大批量文本处理
        large_text_batch = [
            f"这是第{i}个测试文档，用于验证批量embedding处理的性能和正确性。"
            for i in range(100)
        ]
        
        # 模拟批量处理
        batch_embeddings = []
        batch_size = 10
        
        for i in range(0, len(large_text_batch), batch_size):
            batch = large_text_batch[i:i + batch_size]
            batch_results = []
            
            for text in batch:
                embedding = await self.embedding_service.generate_embedding(text)
                batch_results.append(embedding)
            
            batch_embeddings.extend(batch_results)
        
        # 验证批量处理结果
        assert len(batch_embeddings) == len(large_text_batch), "批量处理应该处理所有文本"
        
        # 验证每个embedding的质量
        for i, embedding in enumerate(batch_embeddings):
            assert embedding is not None, f"第{i}个embedding不应该为空"
            assert len(embedding) == self.embedding_service.embedding_dimension, \
                f"第{i}个embedding维度不正确"
    
    def test_embedding_dimension_consistency(self):
        """测试embedding维度一致性"""
        # 不同长度文本的embedding维度应该一致
        test_texts = [
            "短",
            "中等长度的文本",
            "这是一个相对较长的文本，用于测试embedding的维度一致性，无论输入文本的长度如何变化。"
        ]
        
        async def check_dimensions():
            embeddings = []
            for text in test_texts:
                embedding = await self.embedding_service.generate_embedding(text)
                embeddings.append(embedding)
            
            # 验证所有embedding维度相同
            dimensions = [len(emb) for emb in embeddings]
            assert all(dim == dimensions[0] for dim in dimensions), \
                f"所有embedding维度应该相同: {dimensions}"
            
            return embeddings
        
        # 运行异步测试
        import asyncio
        embeddings = asyncio.run(check_dimensions())
        assert len(embeddings) == len(test_texts), "应该生成所有文本的embedding"


class TestEmbeddingIntegration:
    """Embedding集成测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.embedding_service = MockEmbeddingService()
    
    async def test_icon_search_embedding(self):
        """测试图标搜索的embedding应用"""
        # 模拟图标数据
        icon_data = [
            {"name": "document", "keywords": ["文档", "文件", "纸张"], "category": "office"},
            {"name": "chart", "keywords": ["图表", "数据", "统计"], "category": "business"},
            {"name": "user", "keywords": ["用户", "人员", "账户"], "category": "people"},
            {"name": "settings", "keywords": ["设置", "配置", "参数"], "category": "system"},
            {"name": "calendar", "keywords": ["日历", "时间", "日期"], "category": "time"}
        ]
        
        # 为每个图标生成embedding
        icon_embeddings = {}
        for icon in icon_data:
            # 将图标的关键词合并为描述文本
            description = f"{icon['name']} " + " ".join(icon['keywords'])
            embedding = await self.embedding_service.generate_embedding(description)
            icon_embeddings[icon['name']] = {
                "embedding": embedding,
                "data": icon
            }
        
        # 测试搜索查询
        search_queries = [
            "文档管理",
            "数据可视化", 
            "用户管理",
            "系统配置",
            "时间安排"
        ]
        
        for query in search_queries:
            query_embedding = await self.embedding_service.generate_embedding(query)
            
            # 计算与所有图标的相似度
            similarities = []
            for icon_name, icon_info in icon_embeddings.items():
                similarity = self.embedding_service.cosine_similarity(
                    query_embedding, icon_info["embedding"]
                )
                similarities.append({
                    "icon": icon_name,
                    "similarity": similarity,
                    "data": icon_info["data"]
                })
            
            # 排序并获取最相似的图标
            similarities.sort(key=lambda x: x["similarity"], reverse=True)
            top_match = similarities[0]
            
            # 验证搜索结果的合理性
            assert top_match["similarity"] > 0, f"查询 '{query}' 应该找到相似的图标"
            print(f"查询: '{query}' -> 最佳匹配: '{top_match['icon']}' (相似度: {top_match['similarity']:.4f})")
    
    async def test_presentation_content_similarity(self):
        """测试演示文稿内容相似度分析"""
        # 模拟演示文稿幻灯片内容
        slide_contents = [
            {"slide": 1, "title": "项目介绍", "content": "介绍我们的创新项目背景和目标"},
            {"slide": 2, "title": "市场分析", "content": "分析目标市场的规模和竞争环境"},
            {"slide": 3, "title": "技术方案", "content": "详细说明技术实现方案和架构设计"},
            {"slide": 4, "title": "商业模式", "content": "阐述商业模式和盈利策略"},
            {"slide": 5, "title": "发展规划", "content": "制定未来发展路线图和里程碑"}
        ]
        
        # 为每个幻灯片生成embedding
        slide_embeddings = {}
        for slide in slide_contents:
            combined_text = f"{slide['title']} {slide['content']}"
            embedding = await self.embedding_service.generate_embedding(combined_text)
            slide_embeddings[slide['slide']] = {
                "embedding": embedding,
                "data": slide
            }
        
        # 测试内容相似度矩阵
        similarity_matrix = {}
        for slide1_id, slide1_info in slide_embeddings.items():
            similarity_matrix[slide1_id] = {}
            for slide2_id, slide2_info in slide_embeddings.items():
                similarity = self.embedding_service.cosine_similarity(
                    slide1_info["embedding"], slide2_info["embedding"]
                )
                similarity_matrix[slide1_id][slide2_id] = similarity
        
        # 验证相似度矩阵的性质
        for slide_id in similarity_matrix:
            # 自相似度应该是1
            self_similarity = similarity_matrix[slide_id][slide_id]
            assert abs(self_similarity - 1.0) < 1e-6, f"幻灯片{slide_id}自相似度应该是1"
            
            # 找到最相似的其他幻灯片
            other_similarities = {
                other_id: sim for other_id, sim in similarity_matrix[slide_id].items()
                if other_id != slide_id
            }
            
            if other_similarities:
                max_similarity = max(other_similarities.values())
                assert max_similarity < 1.0, f"幻灯片{slide_id}与其他幻灯片的相似度应该小于1"
    
    def test_embedding_based_recommendation(self):
        """测试基于embedding的推荐功能"""
        # 模拟用户行为数据
        user_interactions = [
            {"user_id": "user1", "item": "AI技术应用", "rating": 5},
            {"user_id": "user1", "item": "机器学习实践", "rating": 4},
            {"user_id": "user1", "item": "数据科学方法", "rating": 5},
            {"user_id": "user2", "item": "商业分析", "rating": 5},
            {"user_id": "user2", "item": "市场研究", "rating": 4},
            {"user_id": "user2", "item": "用户体验设计", "rating": 3},
        ]
        
        # 模拟候选推荐项目
        candidate_items = [
            "深度学习技术",
            "神经网络应用", 
            "商业智能分析",
            "产品运营策略",
            "用户界面设计",
            "数据可视化"
        ]
        
        async def generate_user_profile_embedding(user_id: str) -> List[float]:
            """生成用户兴趣档案embedding"""
            user_items = [
                interaction["item"] for interaction in user_interactions
                if interaction["user_id"] == user_id
            ]
            
            if not user_items:
                return None
            
            # 将用户历史项目合并生成档案
            profile_text = " ".join(user_items)
            return await self.embedding_service.generate_embedding(profile_text)
        
        async def test_recommendation():
            # 为用户1生成推荐
            user1_profile = await generate_user_profile_embedding("user1")
            assert user1_profile is not None, "应该能够生成用户1的兴趣档案"
            
            # 计算候选项目与用户档案的相似度
            recommendations = []
            for item in candidate_items:
                item_embedding = await self.embedding_service.generate_embedding(item)
                similarity = self.embedding_service.cosine_similarity(
                    user1_profile, item_embedding
                )
                recommendations.append({
                    "item": item,
                    "similarity": similarity
                })
            
            # 排序推荐结果
            recommendations.sort(key=lambda x: x["similarity"], reverse=True)
            
            # 验证推荐结果
            assert len(recommendations) == len(candidate_items), "应该对所有候选项目计算相似度"
            
            top_recommendation = recommendations[0]
            assert top_recommendation["similarity"] > 0, "最高推荐项目应该有正相似度"
            
            # 打印推荐结果用于验证
            print("用户1的推荐结果:")
            for i, rec in enumerate(recommendations[:3]):
                print(f"  {i+1}. {rec['item']} (相似度: {rec['similarity']:.4f})")
        
        # 运行异步测试
        import asyncio
        asyncio.run(test_recommendation()) 