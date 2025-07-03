"""
Schema模块
统一导入所有Schema定义
"""

# 用户Schema
from .user import UserCreate, UserResponse, UserUpdate

# 基础文档Schema
from .base_document import (
    BaseDocumentCreate, 
    BaseDocumentUpdate, 
    BaseDocumentResponse,
    BaseDocumentListResponse
)

# 演示文稿Schema（包含AI生成相关）
from .presentation import (
    PresentationCreate,
    PresentationUpdate, 
    PresentationResponse,
    PresentationListResponse,
    PaginationInfo,
    OutlineItem,
    OutlineGenerationRequest,
    OutlineGenerationResponse,
    GenerationRequest,
    GenerationResponse,
    TitleGenerationRequest,
    TitleGenerationResponse,
    FileUploadResponse
)

# 自定义主题Schema
from .custom_theme import (
    CustomThemeCreate,
    CustomThemeUpdate,
    CustomThemeResponse,
    CustomThemeListResponse
)

# 收藏功能Schema
from .favorite import (
    FavoriteDocumentCreate,
    FavoriteDocumentResponse,
    FavoriteDocumentListResponse
)

# 生成图片Schema
from .generated_image import (
    GeneratedImageCreate,
    GeneratedImageResponse,
    GeneratedImageListResponse,
    ImageGenerationRequest
)


__all__ = [
    # 用户相关
    "UserCreate", "UserResponse", "UserUpdate",
    
    # 基础文档相关
    "BaseDocumentCreate", "BaseDocumentUpdate", "BaseDocumentResponse", "BaseDocumentListResponse",
    
    # 演示文稿相关
    "PresentationCreate", "PresentationUpdate", "PresentationResponse", "PresentationListResponse",
    "PaginationInfo",
    
    # AI生成相关
    "OutlineItem", "OutlineGenerationRequest", "OutlineGenerationResponse",
    "GenerationRequest", "GenerationResponse",
    "TitleGenerationRequest", "TitleGenerationResponse",
    "FileUploadResponse",
    
    # 自定义主题相关
    "CustomThemeCreate", "CustomThemeUpdate", "CustomThemeResponse", "CustomThemeListResponse",
    
    # 收藏功能相关
    "FavoriteDocumentCreate", "FavoriteDocumentResponse", "FavoriteDocumentListResponse",
    
    # 生成图片相关
    "GeneratedImageCreate", "GeneratedImageResponse", "GeneratedImageListResponse", "ImageGenerationRequest"
] 