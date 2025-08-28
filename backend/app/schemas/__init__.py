"""
Schema模块
统一导入所有Schema定义
"""

# Schema包
# 统一命名规范：与前端Prisma模型保持一致

# 用户相关Schema
from .user import (
    User,
    UserBase,
    UserCreate,
    UserUpdate,
    UserLogin,
    Token,
    TokenData,
)

# 文档相关Schema（统一命名为document）
from .document import (
    BaseDocumentBase,
    BaseDocumentCreate,
    BaseDocumentUpdate,
    BaseDocumentResponse,
    BaseDocumentListResponse,
)

# 演示文稿相关Schema
from .presentation import (
    PresentationBase,
    PresentationCreate,
    PresentationUpdate,
    PresentationResponse,
    PresentationListResponse,
    PresentationGenerationRequest,
    PresentationOutlineGenerationRequest,
    PresentationTitleGenerationRequest,
    PresentationOutlineGenerationResponse,
    PresentationGenerationResponse,
    PresentationTitleGenerationResponse,
    PresentationOutlineResponse,
    FileUploadResponse,
)

# 主题相关Schema（统一命名为theme）
from .theme import (
    CustomThemeBase,
    CustomThemeCreate,
    CustomThemeUpdate,
    CustomThemeResponse,
    CustomThemeListResponse,
)

# 收藏相关Schema
from .favorite import (
    FavoriteDocumentBase,
    FavoriteDocumentCreate,
    FavoriteDocumentResponse,
    FavoriteDocumentListResponse,
    FavoriteStatusResponse,
)

# 图片相关Schema（统一命名为image）
from .image import (
    ImageBase,
    ImageCreate,
    ImageUpdate,
    ImageResponse,
    ImageListResponse,
    ImageFilters,
)
from .image_generation import (
    GeneratedImageBase,
    GeneratedImageCreate,
    GeneratedImageResponse,
    GeneratedImageListResponse,
    ImageGenerationRequest,
    ImageGenerationImageInfo,
    ImageGenerationResponse,
)
from .image_search import (
    ImageSearchRequest,
    ImageSearchResult,
    ImageSearchResponse,
    ImageStatistics,
    ImageStatisticsResponse,
)
from .image_upload import (
    ImageUploadRequest,
    ImageUploadResponse,
    PresignedUrlRequest,
    PresignedUrlResponse,
)

__all__ = [
    # 用户Schema
    "User",
    "UserBase", 
    "UserCreate",
    "UserUpdate",
    "UserLogin",
    "Token",
    "TokenData",
    
    # 文档Schema
    "BaseDocumentBase",
    "BaseDocumentCreate",
    "BaseDocumentUpdate", 
    "BaseDocumentResponse",
    "BaseDocumentListResponse",
    
    # 演示文稿Schema
    "PresentationBase",
    "PresentationCreate",
    "PresentationUpdate",
    "PresentationResponse",
    "PresentationListResponse",
    "PresentationGenerationRequest",
    "PresentationOutlineGenerationRequest",
    "PresentationTitleGenerationRequest",
    "PresentationOutlineGenerationResponse",
    "PresentationGenerationResponse",
    "PresentationTitleGenerationResponse",
    "PresentationOutlineResponse",
    "FileUploadResponse",
    
    # 主题Schema
    "CustomThemeBase",
    "CustomThemeCreate",
    "CustomThemeUpdate",
    "CustomThemeResponse",
    "CustomThemeListResponse",
    
    # 收藏Schema
    "FavoriteDocumentBase",
    "FavoriteDocumentCreate",
    "FavoriteDocumentResponse",
    "FavoriteDocumentListResponse",
    "FavoriteStatusResponse",
    
    # 图片Schema
    "ImageBase",
    "ImageCreate", 
    "ImageUpdate",
    "ImageResponse",
    "ImageListResponse",
    "ImageFilters",
    "GeneratedImageBase",
    "GeneratedImageCreate",
    "GeneratedImageResponse",
    "GeneratedImageListResponse",
    "ImageGenerationRequest",
    "ImageGenerationImageInfo",
    "ImageGenerationResponse",
    "ImageSearchRequest",
    "ImageSearchResult",
    "ImageSearchResponse",
    "ImageStatistics",
    "ImageStatisticsResponse",
    "ImageUploadRequest",
    "ImageUploadResponse",
    "PresignedUrlRequest",
    "PresignedUrlResponse",
] 