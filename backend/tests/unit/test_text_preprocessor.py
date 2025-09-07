"""
文本预处理器单元测试
遵循项目测试规范：快速执行，无外部依赖
"""

import pytest
from unittest.mock import MagicMock, patch

from app.services.image.search.providers.text_preprocessor import TextPreprocessor
from tests.utils.mock_utils import mock_config

@pytest.mark.unit
@pytest.mark.image_service
class TestTextPreprocessor:
    """文本预处理器单元测试类"""
    
    def test_preprocess_short_text(self):
        """测试短文本处理（不需要截断）"""
        preprocessor = TextPreprocessor()
        text = "abstract engineering blueprint"
        
        result = preprocessor.preprocess_search_text(text)
        
        assert result == text
        assert len(result) <= 60
    
    def test_preprocess_long_text_smart_truncate(self):
        """测试长文本智能截断"""
        preprocessor = TextPreprocessor()
        text = "abstract engineering blueprint with layered ai integration showing strategic vision through tactical implementation and operational excellence in digital transformation"
        
        result = preprocessor.preprocess_search_text(text, "smart_truncate")
        
        assert len(result) <= 60
        assert result.endswith(('.', '!', '?', '。', '！', '？')) or ' ' in result
    
    def test_preprocess_long_text_keywords_extract(self):
        """测试长文本关键词提取"""
        preprocessor = TextPreprocessor()
        text = "abstract engineering blueprint with layered ai integration showing strategic vision through tactical implementation"
        
        result = preprocessor.preprocess_search_text(text, "keywords_extract")
        
        assert len(result) <= 60
        # 关键词提取应该返回空格分隔的关键词
        assert ' ' in result or len(result) > 0
    
    def test_preprocess_long_text_simple_truncate(self):
        """测试长文本简单截断"""
        preprocessor = TextPreprocessor()
        text = "abstract engineering blueprint with layered ai integration showing strategic vision through tactical implementation"
        
        result = preprocessor.preprocess_search_text(text, "simple_truncate")
        
        assert len(result) == 60
        assert result == text[:60]
    
    def test_preprocess_chinese_text(self):
        """测试中文文本处理"""
        preprocessor = TextPreprocessor()
        text = "抽象工程蓝图与分层人工智能集成展示通过战术实施和运营卓越实现数字化转型的战略愿景"
        
        result = preprocessor.preprocess_search_text(text)
        
        assert len(result) <= 60
        assert len(result) > 0
    
    def test_preprocess_mixed_language_text(self):
        """测试混合语言文本处理"""
        preprocessor = TextPreprocessor()
        text = "abstract engineering 蓝图 with layered ai 集成 showing strategic 愿景"
        
        result = preprocessor.preprocess_search_text(text)
        
        assert len(result) <= 60
        assert len(result) > 0
    
    def test_preprocess_empty_text(self):
        """测试空文本处理"""
        preprocessor = TextPreprocessor()
        
        result = preprocessor.preprocess_search_text("")
        assert result == ""
        
        result = preprocessor.preprocess_search_text("   ")
        assert result == ""
    
    def test_clean_text_function(self):
        """测试文本清理功能"""
        preprocessor = TextPreprocessor()
        
        # 测试多余空格清理
        text = "  abstract   engineering  blueprint  "
        cleaned = preprocessor._clean_text(text)
        assert cleaned == "abstract engineering blueprint"
        
        # 测试特殊字符清理
        text = "abstract@engineering#blueprint$with%special^characters&"
        cleaned = preprocessor._clean_text(text)
        assert "@" not in cleaned
        assert "#" not in cleaned
    
    def test_get_text_statistics(self):
        """测试文本统计信息获取"""
        preprocessor = TextPreprocessor()
        text = "abstract engineering blueprint"
        
        stats = preprocessor.get_text_statistics(text)
        
        assert stats["original_length"] == len(text)
        assert stats["cleaned_length"] <= len(text)
        assert stats["max_allowed"] == 60
        assert isinstance(stats["needs_processing"], bool)
        assert isinstance(stats["can_be_processed"], bool)

    def test_edge_cases(self):
        """测试边界情况"""
        preprocessor = TextPreprocessor()
        
        # 正好60字符的文本
        exact_60_chars = "a" * 60
        result = preprocessor.preprocess_search_text(exact_60_chars)
        assert len(result) == 60
        
        # 61字符的文本
        text_61_chars = "a" * 61
        result = preprocessor.preprocess_search_text(text_61_chars)
        assert len(result) == 60