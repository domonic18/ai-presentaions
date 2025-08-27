"""
主题服务单元测试
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime
from fastapi import HTTPException

from app.services.theme import CustomThemeService
from app.schemas.theme import CustomThemeCreate, CustomThemeUpdate
from app.models import CustomTheme


@pytest.mark.unit
@pytest.mark.themes
class TestCustomThemeService:
    """主题服务单元测试"""
    
    @pytest.fixture
    def mock_db(self):
        """模拟数据库会话"""
        return AsyncMock()
    
    @pytest.fixture
    def mock_repository(self):
        """模拟主题仓库"""
        return AsyncMock()
    
    @pytest.fixture
    def theme_service(self, mock_db, mock_repository):
        """主题服务实例"""
        service = CustomThemeService(mock_db)
        service.repository = mock_repository
        return service
    
    @pytest.fixture
    def sample_theme_data(self):
        """示例主题数据"""
        return CustomThemeCreate(
            name="测试主题",
            description="这是一个测试主题",
            theme_data={
                "colors": {
                    "primary": "#007bff",
                    "secondary": "#6c757d"
                },
                "fonts": {
                    "title": "Arial",
                    "body": "Roboto"
                }
            },
            is_public=False
        )
    
    @pytest.fixture
    def sample_theme(self):
        """示例主题模型"""
        return CustomTheme(
            id="theme_test123",
            name="测试主题",
            description="这是一个测试主题",
            user_id="user_123",
            theme_data={
                "colors": {
                    "primary": "#007bff",
                    "secondary": "#6c757d"
                },
                "fonts": {
                    "title": "Arial",
                    "body": "Roboto"
                }
            },
            is_public=False,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
    
    async def test_create_theme_success(self, theme_service, mock_repository, sample_theme_data, sample_theme):
        """测试成功创建主题"""
        # Arrange
        user_id = "user_123"
        mock_repository.create_custom_theme.return_value = sample_theme
        
        # Act
        result = await theme_service.create_custom_theme(sample_theme_data, user_id)
        
        # Assert
        assert result.id == "theme_test123"
        assert result.name == "测试主题"
        assert result.user_id == user_id
        assert result.theme_data["colors"]["primary"] == "#007bff"
        mock_repository.create_custom_theme.assert_called_once_with(sample_theme_data, user_id)
    
    async def test_get_theme_by_id_success(self, theme_service, mock_repository, sample_theme):
        """测试成功获取主题详情"""
        # Arrange
        theme_id = "theme_test123"
        user_id = "user_123"
        mock_repository.get_custom_theme_by_id.return_value = sample_theme
        
        # Act
        result = await theme_service.get_custom_theme_by_id(theme_id, user_id)
        
        # Assert
        assert result.id == theme_id
        assert result.name == "测试主题"
        mock_repository.get_custom_theme_by_id.assert_called_once_with(theme_id)
    
    async def test_get_theme_by_id_not_found(self, theme_service, mock_repository):
        """测试主题不存在的情况"""
        # Arrange
        theme_id = "theme_notfound"
        user_id = "user_123"
        mock_repository.get_custom_theme_by_id.return_value = None
        
        # Act & Assert
        result = await theme_service.get_custom_theme_by_id(theme_id, user_id)
        
        assert result is None
    
    async def test_get_theme_access_denied(self, theme_service, mock_repository):
        """测试主题访问权限被拒绝"""
        # Arrange
        theme_id = "theme_test123"
        user_id = "user_456"  # 不同的用户
        
        # 创建其他用户的私有主题
        other_user_theme = CustomTheme(
            id=theme_id,
            name="其他用户主题",
            description="其他用户的私有主题",
            user_id="user_123",  # 主题所有者
            theme_data={"colors": {"primary": "#000000"}},
            is_public=False,  # 私有主题
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        mock_repository.get_custom_theme_by_id.return_value = other_user_theme
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await theme_service.get_custom_theme_by_id(theme_id, user_id)
        
        assert exc_info.value.status_code == 403
        assert "无权访问" in exc_info.value.detail
    
    async def test_get_public_theme_access_allowed(self, theme_service, mock_repository):
        """测试公开主题允许访问"""
        # Arrange
        theme_id = "theme_public123"
        user_id = "user_456"  # 不同的用户
        
        # 创建公开主题
        public_theme = CustomTheme(
            id=theme_id,
            name="公开主题",
            description="这是一个公开主题",
            user_id="user_123",  # 主题所有者
            theme_data={"colors": {"primary": "#00ff00"}},
            is_public=True,  # 公开主题
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        mock_repository.get_custom_theme_by_id.return_value = public_theme
        
        # Act
        result = await theme_service.get_custom_theme_by_id(theme_id, user_id)
        
        # Assert
        assert result.id == theme_id
        assert result.name == "公开主题"
        assert result.is_public == True
    
    async def test_update_theme_success(self, theme_service, mock_repository, sample_theme):
        """测试成功更新主题"""
        # Arrange
        theme_id = "theme_test123"
        user_id = "user_123"
        update_data = CustomThemeUpdate(
            name="更新后的主题名称",
            description="更新后的描述",
            is_public=True
        )
        
        # 模拟获取到的主题
        mock_repository.get_custom_theme_by_id.return_value = sample_theme
        
        # 模拟更新后的主题
        updated_theme = CustomTheme(
            id=theme_id,
            name="更新后的主题名称",
            description="更新后的描述",
            user_id=user_id,
            theme_data=sample_theme.theme_data,
            is_public=True,
            created_at=sample_theme.created_at,
            updated_at=datetime.now()
        )
        mock_repository.update_custom_theme.return_value = updated_theme
        
        # Act
        result = await theme_service.update_custom_theme(theme_id, update_data, user_id)
        
        # Assert
        assert result.name == "更新后的主题名称"
        assert result.description == "更新后的描述"
        assert result.is_public == True
        mock_repository.get_custom_theme_by_id.assert_called_once_with(theme_id)
        mock_repository.update_custom_theme.assert_called_once()
    
    async def test_update_theme_permission_denied(self, theme_service, mock_repository):
        """测试更新主题权限被拒绝"""
        # Arrange
        theme_id = "theme_test123"
        user_id = "user_456"  # 不同的用户
        update_data = CustomThemeUpdate(name="恶意更新")
        
        # 创建其他用户的主题
        other_user_theme = CustomTheme(
            id=theme_id,
            name="其他用户主题",
            user_id="user_123",  # 不同的所有者
            theme_data={},
            is_public=False,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        mock_repository.get_custom_theme_by_id.return_value = other_user_theme
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await theme_service.update_custom_theme(theme_id, update_data, user_id)
        
        assert exc_info.value.status_code == 403
        assert "无权修改" in exc_info.value.detail
    
    async def test_delete_theme_success(self, theme_service, mock_repository, sample_theme):
        """测试成功删除主题"""
        # Arrange
        theme_id = "theme_test123"
        user_id = "user_123"
        mock_repository.get_custom_theme_by_id.return_value = sample_theme
        mock_repository.delete_custom_theme.return_value = True
        
        # Act
        result = await theme_service.delete_custom_theme(theme_id, user_id)
        
        # Assert
        assert result == True
        mock_repository.get_custom_theme_by_id.assert_called_once_with(theme_id)
        mock_repository.delete_custom_theme.assert_called_once_with(theme_id)
    
    async def test_delete_theme_permission_denied(self, theme_service, mock_repository):
        """测试删除主题权限被拒绝"""
        # Arrange
        theme_id = "theme_test123"
        user_id = "user_456"  # 不同的用户
        
        # 创建其他用户的主题
        other_user_theme = CustomTheme(
            id=theme_id,
            name="其他用户主题",
            user_id="user_123",
            theme_data={},
            is_public=False,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        mock_repository.get_custom_theme_by_id.return_value = other_user_theme
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await theme_service.delete_custom_theme(theme_id, user_id)
        
        assert exc_info.value.status_code == 403
        assert "无权删除" in exc_info.value.detail
    
    async def test_get_user_themes_success(self, theme_service, mock_repository):
        """测试成功获取用户主题列表"""
        # Arrange
        user_id = "user_123"
        skip = 0
        limit = 10
        
        # 模拟返回的主题列表
        mock_themes = [
            CustomTheme(
                id=f"theme_{i}",
                name=f"主题{i}",
                user_id=user_id,
                theme_data={"colors": {"primary": f"#00{i:02d}000"}},
                is_public=False,
                created_at=datetime.now(),
                updated_at=datetime.now()
            ) for i in range(3)
        ]
        
        # 确保返回正确的元组格式 (themes, total)
        # 使用side_effect确保每次调用都返回正确的值
        mock_repository.get_custom_themes_by_user = AsyncMock(return_value=(mock_themes, 3))
        
        # Act
        result = await theme_service.list_user_custom_themes(
            user_id=user_id,
            skip=skip,
            limit=limit
        )
        
        # Assert
        assert len(result.themes) == 3
        assert result.total == 3
        assert all(theme.user_id == user_id for theme in result.themes)
        mock_repository.get_custom_themes_by_user.assert_called_once_with(
            user_id,
            skip,
            limit
        )
    
    async def test_get_public_themes_success(self, theme_service, mock_repository):
        """测试成功获取公开主题列表"""
        # Arrange
        skip = 0
        limit = 10
        
        # 模拟返回的公开主题
        mock_themes = [
            CustomTheme(
                id=f"theme_public_{i}",
                name=f"公开主题{i}",
                user_id=f"user_{i}",
                theme_data={"colors": {"primary": f"#ff{i:02d}000"}},
                is_public=True,
                created_at=datetime.now(),
                updated_at=datetime.now()
            ) for i in range(2)
        ]
        
        mock_repository.get_public_custom_themes.return_value = (mock_themes, 2)
        
        # Act
        result = await theme_service.list_public_custom_themes(
            skip=skip,
            limit=limit
        )
        
        # Assert
        assert len(result.themes) == 2
        assert result.total == 2
        assert all(theme.is_public for theme in result.themes)
        mock_repository.get_public_custom_themes.assert_called_once_with(
            skip,
            limit
        ) 