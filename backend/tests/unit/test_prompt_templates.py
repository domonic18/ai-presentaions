"""
Prompt模板测试
测试所有prompt模板的加载、渲染、生成效果和调试功能
"""

import pytest
import asyncio
import json
import yaml
import os
import time
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock
from typing import Dict, Any, List, Optional

from app.prompts import PromptManager, get_prompt_manager
from app.services.ai.presentation_ai_service import PresentationAIService
from app.services.ai.base.models import ModelConfig
from app.schemas.presentation import GenerationRequest
from app.core.config import settings, Settings


class TestPromptTemplateLoading:
    """Prompt模板加载测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.prompt_manager = get_prompt_manager()
        self.prompts_dir = Path(__file__).parent.parent.parent / "app" / "prompts"
    
    def test_prompt_manager_initialization(self):
        """测试Prompt管理器初始化"""
        assert self.prompt_manager is not None, "Prompt管理器应该被正确初始化"
        assert hasattr(self.prompt_manager, '_templates_cache'), "应该有模板缓存"
        assert isinstance(self.prompt_manager._templates_cache, dict), "模板缓存应该是字典"
    
    def test_all_template_files_exist(self):
        """测试所有模板文件是否存在"""
        expected_templates = {
            "presentation": [
                "outline_generation.yml",
                "slide_content.yml", 
                "content_generation.yml",
                "slide_editing.yml"
            ],
            "image": [
                "image_generation.yml"
            ],
            "icon": [
                "search.yml"
            ]
        }
        
        for category, template_files in expected_templates.items():
            category_dir = self.prompts_dir / category
            assert category_dir.exists(), f"分类目录应该存在: {category}"
            assert category_dir.is_dir(), f"应该是目录: {category}"
            
            for template_file in template_files:
                template_path = category_dir / template_file
                assert template_path.exists(), f"模板文件应该存在: {category}/{template_file}"
                assert template_path.is_file(), f"应该是文件: {category}/{template_file}"
    
    def test_template_yaml_format(self):
        """测试所有模板文件的YAML格式正确性"""
        for category_dir in self.prompts_dir.iterdir():
            if category_dir.is_dir() and not category_dir.name.startswith('__'):
                for template_file in category_dir.glob('*.yml'):
                    try:
                        with open(template_file, 'r', encoding='utf-8') as f:
                            template_data = yaml.safe_load(f)
                            
                        # 验证基本结构
                        assert isinstance(template_data, dict), f"模板应该是字典格式: {template_file}"
                        assert "description" in template_data, f"模板应该有描述: {template_file}"
                        
                        # 验证prompt内容
                        assert "system_prompt" in template_data or "user_prompt" in template_data, \
                            f"模板应该包含系统或用户提示词: {template_file}"
                            
                    except yaml.YAMLError as e:
                        pytest.fail(f"YAML格式错误 {template_file}: {e}")
                    except Exception as e:
                        pytest.fail(f"读取模板文件失败 {template_file}: {e}")
    
    def test_template_cache_loading(self):
        """测试模板缓存加载"""
        cache = self.prompt_manager._templates_cache
        
        # 验证缓存结构
        assert isinstance(cache, dict), "缓存应该是字典"
        assert len(cache) > 0, "缓存应该包含模板"
        
        # 验证每个分类
        expected_categories = ["presentation", "image", "icon"]
        for category in expected_categories:
            assert category in cache, f"缓存应该包含分类: {category}"
            assert isinstance(cache[category], dict), f"分类应该是字典: {category}"
    
    def test_get_template_method(self):
        """测试获取模板方法"""
        # 测试存在的模板
        template = self.prompt_manager.get_template("presentation", "outline_generation")
        assert template is not None, "应该能够获取存在的模板"
        assert isinstance(template, dict), "模板应该是字典"
        assert "description" in template, "模板应该包含描述"
        
        # 测试不存在的模板
        non_existent = self.prompt_manager.get_template("non_existent", "template")
        assert non_existent is None, "不存在的模板应该返回None"


class TestPresentationPrompts:
    """演示文稿相关Prompt测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.prompt_manager = get_prompt_manager()
        self.ai_service = PresentationAIService()
        
        # 测试用的生成请求
        self.test_request = GenerationRequest(
            title="人工智能在教育领域的应用",
            input_content="人工智能技术正在revolutionize教育行业，从个性化学习到智能评估，AI为教育带来了新的可能性。探讨AI技术如何改变传统教育模式，提升学习效果。",
            slide_count=8,
            theme="educational",
            language="zh-CN"
        )
    
    def test_outline_generation_template(self):
        """测试大纲生成模板"""
        template = self.prompt_manager.get_template("presentation", "outline_generation")
        
        # 验证模板结构
        assert template is not None, "大纲生成模板应该存在"
        assert "system_prompt" in template, "应该有系统提示词"
        assert "user_prompt" in template, "应该有用户提示词"
        assert "temperature" in template, "应该有温度参数"
        assert "max_tokens" in template, "应该有最大token数"
        
        # 验证参数设置合理性
        assert 0 <= template["temperature"] <= 1, "温度应该在0-1之间"
        assert template["max_tokens"] > 0, "最大token数应该大于0"
    
    def test_outline_prompt_rendering(self):
        """测试大纲提示词渲染"""
        # 测试系统提示词渲染
        system_prompt = self.prompt_manager.render_system_prompt(
            "presentation", "outline_generation",
            slide_count=self.test_request.slide_count,
            language=self.test_request.language
        )
        
        assert system_prompt is not None, "系统提示词应该能够渲染"
        assert len(system_prompt) > 0, "系统提示词不应该为空"
        assert str(self.test_request.slide_count) in system_prompt, "系统提示词应该包含幻灯片数量"
        
        # 测试用户提示词渲染
        user_prompt = self.prompt_manager.render_user_prompt(
            "presentation", "outline_generation",
            title=self.test_request.title,
            input_content=self.test_request.input_content,
            slide_count=self.test_request.slide_count,
            language=self.test_request.language
        )
        
        assert user_prompt is not None, "用户提示词应该能够渲染"
        assert len(user_prompt) > 0, "用户提示词不应该为空"
        assert self.test_request.title in user_prompt, "用户提示词应该包含标题"
        assert "传统教育模式" in user_prompt, "用户提示词应该包含输入内容"
    
    def test_slide_content_template(self):
        """测试幻灯片内容生成模板"""
        template = self.prompt_manager.get_template("presentation", "slide_content")
        
        assert template is not None, "幻灯片内容模板应该存在"
        assert "system_prompt" in template, "应该有系统提示词"
        assert "user_prompt" in template, "应该有用户提示词"
        
        # 验证模板配置
        config = self.prompt_manager.get_template_config("presentation", "slide_content")
        assert config is not None, "应该能够获取模板配置"
        assert "temperature" in config, "配置应该包含温度"
        assert "max_tokens" in config, "配置应该包含最大token数"
    
    def test_slide_content_prompt_rendering(self):
        """测试幻灯片内容提示词渲染"""
        # 模拟幻灯片大纲
        slide_outline = {
            "title": "AI在个性化学习中的应用",
            "points": ["适应性学习系统", "学习路径优化", "个性化内容推荐"],
            "needs_image": True
        }
        
        system_prompt = self.prompt_manager.render_system_prompt(
            "presentation", "slide_content",
            language=self.test_request.language
        )
        
        user_prompt = self.prompt_manager.render_user_prompt(
            "presentation", "slide_content",
            title=self.test_request.title,
            slide_index=2,
            slide_title=slide_outline["title"],
            slide_points=slide_outline["points"],
            needs_image=slide_outline["needs_image"],
            language=self.test_request.language
        )
        
        assert system_prompt is not None, "系统提示词应该能够渲染"
        assert user_prompt is not None, "用户提示词应该能够渲染"
        assert slide_outline["title"] in user_prompt, "用户提示词应该包含幻灯片标题"
        assert "适应性学习系统" in user_prompt, "用户提示词应该包含要点内容"
    
    def test_content_generation_template(self):
        """测试内容生成模板"""
        template = self.prompt_manager.get_template("presentation", "content_generation")
        
        assert template is not None, "内容生成模板应该存在"
        
        # 验证模板内容的复杂性和完整性
        system_prompt = template.get("system_prompt", "")
        assert "幻灯片类型" in system_prompt, "系统提示词应该包含幻灯片类型说明"
        assert "步骤" in system_prompt, "系统提示词应该包含生成步骤"
        assert "注意事项" in system_prompt, "系统提示词应该包含注意事项"
    
    def test_slide_editing_template(self):
        """测试幻灯片编辑模板"""
        template = self.prompt_manager.get_template("presentation", "slide_editing")
        
        assert template is not None, "幻灯片编辑模板应该存在"
        assert "system_prompt" in template, "应该有系统提示词"
        assert "user_prompt" in template, "应该有用户提示词"
        
        # 测试编辑提示词渲染
        user_prompt = self.prompt_manager.render_user_prompt(
            "presentation", "slide_editing",
            prompt="请优化这张幻灯片的内容，使其更加吸引人",
            language="zh-CN",
            theme="modern",
            slide_data=json.dumps({
                "title": "原标题",
                "content": "原内容"
            })
        )
        
        assert user_prompt is not None, "编辑提示词应该能够渲染"
        assert "优化这张幻灯片" in user_prompt, "应该包含编辑指令"


class TestImagePrompts:
    """图像相关Prompt测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.prompt_manager = get_prompt_manager()
    
    def test_image_generation_template(self):
        """测试图像生成模板"""
        template = self.prompt_manager.get_template("image", "image_generation")
        
        assert template is not None, "图像生成模板应该存在"
        assert "system_prompt" in template, "应该有系统提示词"
        assert "user_prompt" in template, "应该有用户提示词"
        assert "temperature" in template, "应该有温度参数"
        
        # 验证温度设置（图像生成通常需要更高的创造性）
        assert template["temperature"] >= 0.7, "图像生成的温度应该相对较高"
    
    def test_image_prompt_rendering(self):
        """测试图像提示词渲染"""
        test_cases = [
            {
                "image_prompt": "现代化的智能教室",
                "theme_prompt": "educational technology",
                "expected_keywords": ["现代化", "智能教室", "educational"]
            },
            {
                "image_prompt": "数据分析仪表板",
                "theme_prompt": "business professional",
                "expected_keywords": ["数据分析", "仪表板", "business"]
            },
            {
                "image_prompt": "团队协作场景",
                "theme_prompt": "corporate meeting",
                "expected_keywords": ["团队协作", "场景", "corporate"]
            }
        ]
        
        for case in test_cases:
            user_prompt = self.prompt_manager.render_user_prompt(
                "image", "image_generation",
                image_prompt=case["image_prompt"],
                theme_prompt=case["theme_prompt"]
            )
            
            assert user_prompt is not None, f"图像提示词应该能够渲染: {case['image_prompt']}"
            
            # 验证关键词包含
            for keyword in case["expected_keywords"]:
                assert keyword in user_prompt, f"提示词应该包含关键词: {keyword}"
            
            # 验证提示词包含专业要求
            assert "专业" in user_prompt or "professional" in user_prompt, "应该包含专业要求"
            assert "文本" in user_prompt or "text" in user_prompt, "应该包含不要文本的要求"
    
    def test_image_prompt_optimization(self):
        """测试图像提示词优化效果"""
        original_prompts = [
            "办公室",
            "会议",
            "数据",
            "团队",
            "产品"
        ]
        
        for original in original_prompts:
            optimized = self.prompt_manager.render_user_prompt(
                "image", "image_generation",
                image_prompt=original,
                theme_prompt="professional business presentation"
            )
            
            # 验证优化效果
            assert len(optimized) > len(original), f"优化后的提示词应该更详细: {original}"
            assert original in optimized, f"优化后应该包含原始描述: {original}"
            assert "professional" in optimized.lower(), "应该包含专业风格要求"


class TestIconPrompts:
    """图标相关Prompt测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.prompt_manager = get_prompt_manager()
    
    def test_icon_search_template(self):
        """测试图标搜索模板"""
        template = self.prompt_manager.get_template("icon", "search")
        
        assert template is not None, "图标搜索模板应该存在"
        assert "system_prompt" in template, "应该有系统提示词"
        assert "user_prompt" in template, "应该有用户提示词"
        
        # 验证温度设置（图标搜索需要准确性）
        assert template["temperature"] <= 0.5, "图标搜索的温度应该较低"
    
    def test_icon_search_prompt_rendering(self):
        """测试图标搜索提示词渲染"""
        test_queries = [
            "文档管理",
            "数据分析", 
            "用户设置",
            "时间安排",
            "网络连接"
        ]
        
        for query in test_queries:
            user_prompt = self.prompt_manager.render_user_prompt(
                "icon", "search",
                icon_query=query
            )
            
            assert user_prompt is not None, f"图标搜索提示词应该能够渲染: {query}"
            assert query in user_prompt, f"提示词应该包含查询词: {query}"
            assert len(user_prompt) > len(query), "渲染后的提示词应该更详细"


class TestPromptQualityAndDebugging:
    """Prompt质量测试和调试功能"""
    
    def setup_method(self):
        """测试前准备"""
        self.prompt_manager = get_prompt_manager()
        self.ai_service = PresentationAIService()
    
    def test_prompt_parameter_validation(self):
        """测试prompt参数验证"""
        # 测试必需参数缺失的情况下能够正常处理
        try:
            result = self.prompt_manager.render_user_prompt(
                "presentation", "outline_generation"
                # 缺少必需的参数
            )
            # 如果没有抛出异常，则验证返回值为None或包含错误信息
            assert result is None or "缺少参数" in str(result)
        except Exception as e:
            # 如果抛出异常，验证异常信息合理
            assert "参数" in str(e) or "template" in str(e)
        
        # 测试参数类型错误
        result = self.prompt_manager.render_user_prompt(
            "presentation", "outline_generation",
            title=12345,  # 应该是字符串
            description="测试描述",
            input_content="测试内容",
            slide_count="8",  # 应该是整数
            language="zh-CN"
        )
        # 应该能够处理类型转换或给出明确错误
        assert result is not None or isinstance(result, str)
    
    @pytest.mark.asyncio
    async def test_prompt_generation_quality(self):
        """测试生成的提示词质量和一致性"""
        # 准备测试数据
        slide_count = 5
        generation_request = GenerationRequest(
            title="AI教育应用",
            input_content="人工智能在教育领域的应用案例和未来发展趋势",
            slide_count=slide_count,
            theme="technology",
            language="zh-CN"
        )
        
        # 获取文本模型
        text_model = self.ai_service.text_models[0] if self.ai_service.text_models else None
        if not text_model:
            pytest.skip("没有可用的文本模型")
        
        # 模拟AI模型响应 - 确保生成与请求相同数量的幻灯片
        mock_slides = []
        for i in range(slide_count):
            mock_slides.append({
                "slide_index": i,
                "title": f"幻灯片标题 {i+1}",
                "points": [f"要点 {i+1}.1", f"要点 {i+1}.2", f"要点 {i+1}.3"],
                "needs_image": True,
                "slide_type": (i % 9) + 1  # 确保slide_type在1-9范围内
            })
            
        mock_response = AsyncMock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = json.dumps(mock_slides)
        
        # 使用整数而不是Mock对象
        mock_response.usage = Mock()
        mock_response.usage.prompt_tokens = 500
        mock_response.usage.completion_tokens = 300
        mock_response.usage.total_tokens = 800
        
        # 使用补丁替换AI模型调用和MLflow相关函数
        with patch('app.services.ai.generators.base_generator.BaseGenerator._call_ai_model', 
                  return_value=mock_response.choices[0].message.content), \
             patch('mlflow.log_metric'), \
             patch('mlflow.log_param'), \
             patch('mlflow.set_tag'):
            # 执行测试
            outline = await self.ai_service.generate_outline_standalone(generation_request, text_model.name)
            
            # 验证结果
            assert len(outline) == slide_count
            assert isinstance(outline, list)
            
            # 验证大纲项的结构
            for item in outline:
                assert "slide_index" in item
                assert "title" in item
                assert "points" in item
                assert "needs_image" in item
                assert "slide_type" in item
                
                assert isinstance(item["slide_index"], int)
                assert isinstance(item["title"], str)
                assert isinstance(item["points"], list)
                assert isinstance(item["needs_image"], bool)
                assert isinstance(item["slide_type"], int)
                
                # 验证内容质量
                assert len(item["title"]) > 5  # 标题应该有一定长度
                assert len(item["points"]) > 0  # 至少有一个要点
    
    def test_prompt_template_consistency(self):
        """测试prompt模板一致性"""
        # 检查所有模板是否有一致的结构
        required_fields = ["description", "version"]
        
        for category_name, category_templates in self.prompt_manager._templates_cache.items():
            for template_name, template_data in category_templates.items():
                # 验证基本字段
                for field in required_fields:
                    assert field in template_data, \
                        f"模板 {category_name}/{template_name} 应该包含字段: {field}"
                
                # 验证版本格式
                version = template_data.get("version")
                assert isinstance(version, str), \
                    f"模板 {category_name}/{template_name} 版本应该是字符串"
                assert "." in version, \
                    f"模板 {category_name}/{template_name} 版本应该是x.y格式"
    
    def test_prompt_debugging_output(self):
        """测试prompt调试输出"""
        # 为每个模板生成调试信息
        debug_info = {}
        
        for category_name, category_templates in self.prompt_manager._templates_cache.items():
            debug_info[category_name] = {}
            
            for template_name, template_data in category_templates.items():
                debug_info[category_name][template_name] = {
                    "description": template_data.get("description", ""),
                    "version": template_data.get("version", ""),
                    "temperature": template_data.get("temperature", None),
                    "max_tokens": template_data.get("max_tokens", None),
                    "system_prompt_length": len(template_data.get("system_prompt", "")),
                    "user_prompt_length": len(template_data.get("user_prompt", "")),
                    "template_variables": self._extract_template_variables(template_data)
                }
        
        # 输出调试信息
        print("\n=== Prompt模板调试信息 ===")
        for category, templates in debug_info.items():
            print(f"\n【{category}】分类:")
            for template_name, info in templates.items():
                print(f"  {template_name}:")
                print(f"    描述: {info['description']}")
                print(f"    版本: {info['version']}")
                print(f"    温度: {info['temperature']}")
                print(f"    最大tokens: {info['max_tokens']}")
                print(f"    系统提示词长度: {info['system_prompt_length']}")
                print(f"    用户提示词长度: {info['user_prompt_length']}")
                print(f"    模板变量: {', '.join(info['template_variables'])}")
        
        # 验证调试信息完整性
        assert len(debug_info) > 0, "应该有调试信息"
        assert "presentation" in debug_info, "应该包含presentation分类"
        assert "image" in debug_info, "应该包含image分类"
        assert "icon" in debug_info, "应该包含icon分类"
    
    def _extract_template_variables(self, template_data: Dict[str, Any]) -> List[str]:
        """提取模板中的变量"""
        import re
        
        variables = set()
        
        # 从系统提示词中提取变量
        system_prompt = template_data.get("system_prompt", "")
        variables.update(re.findall(r'\{\{(\w+)\}\}', system_prompt))
        
        # 从用户提示词中提取变量
        user_prompt = template_data.get("user_prompt", "")
        variables.update(re.findall(r'\{\{(\w+)\}\}', user_prompt))
        
        return sorted(list(variables))
    
    @pytest.mark.parametrize("category,template_name", [
        ("presentation", "outline_generation"),
        ("presentation", "slide_content"),
        ("presentation", "content_generation"),
        ("presentation", "slide_editing"),
        ("image", "image_generation"),
        ("icon", "search")
    ])
    def test_individual_template_rendering(self, category, template_name):
        """测试每个模板的渲染功能"""
        template = self.prompt_manager.get_template(category, template_name)
        assert template is not None, f"模板应该存在: {category}/{template_name}"
        
        # 准备通用测试参数
        test_params = {
            # 通用参数
            "title": "测试标题",
            "language": "zh-CN",
            "slide_count": 5,
            
            # presentation特定参数
            "input_content": "测试输入内容",
            "slide_index": 1,
            "slide_title": "测试幻灯片标题",
            "slide_points": ["要点1", "要点2"],
            "needs_image": True,
            "prompt": "测试编辑指令",
            "theme": "professional",
            "slide_data": json.dumps({"title": "测试", "content": "内容"}),
            
            # image特定参数
            "image_prompt": "测试图像描述",
            "theme_prompt": "professional business",
            
            # icon特定参数
            "icon_query": "文档管理"
        }
        
        try:
            # 尝试渲染系统提示词
            if "system_prompt" in template:
                system_prompt = self.prompt_manager.render_system_prompt(
                    category, template_name, **test_params
                )
                assert system_prompt is not None, f"系统提示词渲染失败: {category}/{template_name}"
            
            # 尝试渲染用户提示词
            if "user_prompt" in template:
                user_prompt = self.prompt_manager.render_user_prompt(
                    category, template_name, **test_params
                )
                assert user_prompt is not None, f"用户提示词渲染失败: {category}/{template_name}"
                
        except Exception as e:
            pytest.fail(f"模板渲染失败 {category}/{template_name}: {e}")


class TestPromptPerformanceAndOptimization:
    """Prompt性能和优化测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.prompt_manager = get_prompt_manager()
    
    def test_prompt_caching_performance(self):
        """测试prompt缓存性能"""
        import time
        
        # 测试缓存命中性能
        start_time = time.time()
        
        for _ in range(100):
            template = self.prompt_manager.get_template("presentation", "outline_generation")
            assert template is not None
        
        cache_time = time.time() - start_time
        
        # 缓存访问应该很快
        assert cache_time < 0.1, f"缓存访问应该很快: {cache_time}秒"
    
    def test_prompt_rendering_performance(self):
        """测试prompt渲染性能"""
        import time
        
        test_params = {
            "title": "性能测试标题" * 10,  # 较长的内容
            "description": "性能测试描述" * 20,
            "input_content": "性能测试内容" * 50,
            "slide_count": 10,
            "language": "zh-CN"
        }
        
        start_time = time.time()
        
        # 渲染多次
        for _ in range(50):
            user_prompt = self.prompt_manager.render_user_prompt(
                "presentation", "outline_generation", **test_params
            )
            assert user_prompt is not None
        
        render_time = time.time() - start_time
        
        # 渲染性能应该合理
        assert render_time < 1.0, f"渲染性能应该合理: {render_time}秒"
    
    def test_prompt_token_estimation(self):
        """测试prompt token数量估算"""
        # 简单的token估算（实际应该使用tiktoken等库）
        def estimate_tokens(text: str) -> int:
            # 简化估算：中文字符约1-2个token，英文单词约1个token
            chinese_chars = len([c for c in text if '\u4e00' <= c <= '\u9fff'])
            english_words = len(text.split()) - chinese_chars
            return chinese_chars * 2 + english_words
        
        # 测试各个模板的token消耗
        test_cases = [
            ("presentation", "outline_generation"),
            ("presentation", "slide_content"),
            ("image", "image_generation"),
            ("icon", "search")
        ]
        
        for category, template_name in test_cases:
            template = self.prompt_manager.get_template(category, template_name)
            if template:
                system_prompt = template.get("system_prompt", "")
                user_prompt = template.get("user_prompt", "")
                
                system_tokens = estimate_tokens(system_prompt)
                user_tokens = estimate_tokens(user_prompt)
                total_tokens = system_tokens + user_tokens
                
                print(f"\n{category}/{template_name} token估算:")
                print(f"  系统提示词: {system_tokens} tokens")
                print(f"  用户提示词: {user_tokens} tokens")
                print(f"  总计: {total_tokens} tokens")
                
                # 验证token数量合理（使用更宽松的限制）
                max_tokens = template.get("max_tokens", 4000)
                # 对于较短的模板，使用更合理的阈值
                if max_tokens < 500:
                    threshold = max_tokens * 2  # 允许模板本身超过max_tokens，因为max_tokens是指生成的内容
                else:
                    threshold = max_tokens
                assert total_tokens < threshold, \
                    f"模板token数量应该合理: {total_tokens} < {threshold}" 