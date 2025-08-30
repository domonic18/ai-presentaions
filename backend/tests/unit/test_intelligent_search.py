"""
智能图片检索服务单元测试 - 重构版本
遵循项目测试规范：快速执行，无外部依赖
"""

import pytest
import hashlib
from unittest.mock import AsyncMock, MagicMock, patch
from typing import List, Dict, Any

from app.services.image.intelligent_search import IntelligentImageSearchService
from app.services.image.intelligent.base_search import SearchResult


@pytest.mark.unit
@pytest.mark.intelligent_search
class TestIntelligentImageSearchService:
    """智能图片检索服务单元测试类"""
    
    @pytest.fixture
    def mock_db(self):
        """模拟数据库会话"""
        return AsyncMock()
    
    @pytest.fixture
    def mock_repository(self):
        """模拟图片仓库"""
        mock_repo = MagicMock()
        mock_repo.get_by_prompt_hash = AsyncMock()
        mock_repo.get_user_generated_images = AsyncMock()
        mock_repo.get_all_generated_images = AsyncMock()
        mock_repo.count_user_images = AsyncMock()
        mock_repo.count_cos_stored_images = AsyncMock()
        mock_repo.count_local_stored_images = AsyncMock()
        return mock_repo
    
    @pytest.fixture
    def mock_cos_service(self):
        """模拟COS存储服务"""
        mock_cos = MagicMock()
        mock_cos.generate_presigned_url = MagicMock(return_value="https://example.com/test.jpg")
        return mock_cos
    
    @pytest.fixture
    def search_service(self, mock_db, mock_repository, mock_cos_service):
        """创建智能检索服务实例 - 重构版本"""
        with patch('app.services.image.intelligent_search.ExactSearchService') as mock_exact, \
             patch('app.services.image.intelligent_search.SemanticSearchService') as mock_semantic, \
             patch('app.services.image.intelligent_search.MetaInsightService') as mock_meta:
            
            service = IntelligentImageSearchService(mock_db, mock_cos_service)
            service.repository = mock_repository
            
            # 配置模拟搜索服务
            service.exact_search = mock_exact.return_value
            service.semantic_search = mock_semantic.return_value
            service.meta_insight = mock_meta.return_value
            
            return service
    
    def test_generate_prompt_hash(self, search_service):
        """测试提示词哈希生成"""
        # 测试基本哈希生成
        prompt = "test prompt"
        model_name = "test_model"
        hash1 = search_service._generate_prompt_hash(prompt, model_name)
        hash2 = search_service._generate_prompt_hash(prompt, model_name)
        
        assert hash1 == hash2  # 相同输入应该产生相同哈希
        assert len(hash1) == 64  # SHA256哈希长度
        assert all(c in '0123456789abcdef' for c in hash1)  # 十六进制格式
        
        # 测试带尺寸的哈希生成
        hash_with_size = search_service._generate_prompt_hash(prompt, model_name, 1024, 768)
        hash_without_size = search_service._generate_prompt_hash(prompt, model_name)
        
        assert hash_with_size != hash_without_size  # 不同输入应该产生不同哈希
        
        # 验证哈希输入格式
        expected_input = f"{prompt}|{model_name}|1024x768"
        expected_hash = hashlib.sha256(expected_input.encode('utf-8')).hexdigest()
        assert hash_with_size == expected_hash
    
    def test_calculate_text_similarity(self, search_service):
        """测试文本相似度计算"""
        # 测试完全相同的文本
        text1 = "hello world"
        text2 = "hello world"
        similarity = search_service._calculate_text_similarity(text1, text2)
        assert similarity == 1.0
        
        # 测试部分相同的文本
        text1 = "hello world"
        text2 = "hello there"
        similarity = search_service._calculate_text_similarity(text1, text2)
        assert similarity == 0.3333333333333333  # 1个共同词，3个总词
        
        # 测试完全不同的文本
        text1 = "hello world"
        text2 = "goodbye universe"
        similarity = search_service._calculate_text_similarity(text1, text2)
        assert similarity == 0.0
        
        # 测试空文本
        text1 = ""
        text2 = "hello world"
        similarity = search_service._calculate_text_similarity(text1, text2)
        assert similarity == 0.0
        
        # 测试大小写不敏感
        text1 = "Hello World"
        text2 = "hello world"
        similarity = search_service._calculate_text_similarity(text1, text2)
        assert similarity == 1.0
    
    @pytest.mark.asyncio
    async def test_search_existing_images_exact_match(self, search_service, mock_repository):
        """测试搜索已存在图片 - 精确匹配"""
        # 模拟精确匹配结果
        exact_result = SearchResult(
            image_id="test_id",
            score=100.0,
            match_type="exact_match_user",
            confidence=1.0
        )
        
        # 模拟图片数据
        mock_image = MagicMock()
        mock_image.id = "test_id"
        mock_image.prompt = "test prompt"
        mock_image.model_name = "test_model"
        mock_image.width = 1024
        mock_image.height = 768
        mock_image.cos_key = "test/cos/key.jpg"
        mock_image.cos_bucket = "test_bucket"
        mock_image.cos_region = "test_region"
        mock_image.created_at = "2024-01-01T00:00:00"
        
        # 配置模拟
        search_service.exact_search.search.return_value = [exact_result]
        mock_repository.get_image_by_id.return_value = mock_image
        
        # 执行搜索
        results = await search_service.search_existing_images(
            prompt="test prompt",
            model_name="test_model",
            user_id="test_user",
            width=1024,
            height=768,
            search_strategy="exact"
        )
        
        # 验证结果
        assert len(results) == 1
        assert results[0]["id"] == "test_id"
        assert results[0]["match_type"] == "exact_match_user"
        assert results[0]["confidence"] == 1.0
        assert results[0]["score"] == 100.0
        
        # 验证调用
        search_service.exact_search.search.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_search_existing_images_no_match(self, search_service, mock_repository):
        """测试搜索已存在图片 - 无匹配"""
        # 模拟无匹配结果
        mock_repository.get_by_prompt_hash.return_value = []
        mock_repository.get_user_generated_images.return_value = ([], 0)
        mock_repository.get_all_generated_images.return_value = []
        
        # 执行搜索
        results = await search_service.search_existing_images(
            prompt="new prompt",
            model_name="test_model",
            user_id="test_user"
        )
        
        # 验证结果
        assert len(results) == 0
        
        # 验证调用链
        assert mock_repository.get_by_prompt_hash.call_count == 2  # 用户内搜索和全局搜索
        mock_repository.get_user_generated_images.assert_called_once()
        mock_repository.get_all_generated_images.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_search_user_similar_images(self, search_service, mock_repository):
        """测试用户内相似图片搜索"""
        # 模拟用户图片
        mock_image1 = MagicMock()
        mock_image1.prompt = "hello world test"
        mock_image1.id = "img1"
        mock_image1.model_name = "test_model"
        mock_image1.cos_key = None
        mock_image1.cos_bucket = None
        mock_image1.cos_region = None
        
        mock_image2 = MagicMock()
        mock_image2.prompt = "goodbye universe"
        mock_image2.id = "img2"
        mock_image2.model_name = "test_model"
        mock_image2.cos_key = None
        mock_image2.cos_bucket = None
        mock_image2.cos_region = None
        
        mock_repository.get_user_generated_images.return_value = ([mock_image1, mock_image2], 2)
        
        # 执行搜索 - 使用更宽松的阈值
        results = await search_service._search_user_similar_images(
            prompt="hello world",
            user_id="test_user",
            limit=5
        )
        
        # 验证结果
        assert len(results) == 1
        assert results[0]["id"] == "img1"
        assert results[0]["match_type"] == "user_similar"
        
        # 验证调用
        mock_repository.get_user_generated_images.assert_called_once_with("test_user", 0, 100)
    
    @pytest.mark.asyncio
    async def test_format_search_results(self, search_service):
        """测试搜索结果格式化"""
        # 模拟图片对象
        mock_image = MagicMock()
        mock_image.id = "test_id"
        mock_image.prompt = "test prompt"
        mock_image.prompt_hash = "test_hash"
        mock_image.model_name = "test_model"
        mock_image.width = 1024
        mock_image.height = 768
        mock_image.file_size = 1024
        mock_image.mime_type = "image/jpeg"
        mock_image.created_at = "2024-01-01T00:00:00"
        mock_image.cos_key = "test/cos/key.jpg"
        mock_image.cos_bucket = "test_bucket"
        mock_image.cos_region = "test_region"
        
        # 执行格式化
        results = await search_service._format_search_results([mock_image], "exact_match_user")
        
        # 验证结果
        assert len(results) == 1
        result = results[0]
        
        assert result["id"] == "test_id"
        assert result["prompt"] == "test prompt"
        assert result["prompt_hash"] == "test_hash"
        assert result["model_name"] == "test_model"
        assert result["width"] == 1024
        assert result["height"] == 768
        assert result["file_size"] == 1024
        assert result["mime_type"] == "image/jpeg"
        assert result["created_at"] == "2024-01-01T00:00:00"
        assert result["cos_key"] == "test/cos/key.jpg"
        assert result["cos_bucket"] == "test_bucket"
        assert result["cos_region"] == "test_region"
        assert result["access_url"] == "https://example.com/test.jpg"
        assert result["match_type"] == "exact_match_user"
        assert result["confidence"] == 1.0
    
    @pytest.mark.asyncio
    async def test_get_search_statistics(self, search_service, mock_repository):
        """测试获取搜索统计信息"""
        # 模拟统计数据
        mock_repository.count_user_images.return_value = 100
        mock_repository.count_cos_stored_images.return_value = 80
        mock_repository.count_local_stored_images.return_value = 20
        
        # 执行统计
        stats = await search_service.get_search_statistics("test_user")
        
        # 验证结果
        assert stats["total_images"] == 100
        assert stats["cos_stored"] == 80
        assert stats["local_stored"] == 20
        assert stats["cos_usage_percentage"] == 80.0
        
        # 验证调用
        mock_repository.count_user_images.assert_called_once_with("test_user")
        mock_repository.count_cos_stored_images.assert_called_once_with("test_user")
        mock_repository.count_local_stored_images.assert_called_once_with("test_user")
    
    @pytest.mark.asyncio
    async def test_search_existing_images_error_handling(self, search_service, mock_repository):
        """测试搜索错误处理"""
        # 模拟异常
        mock_repository.get_by_prompt_hash.side_effect = Exception("Database error")
        
        # 执行搜索
        results = await search_service.search_existing_images(
            prompt="test prompt",
            model_name="test_model",
            user_id="test_user"
        )
        
        # 验证结果
        assert len(results) == 0
        
        # 验证异常被记录
        mock_repository.get_by_prompt_hash.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__])
