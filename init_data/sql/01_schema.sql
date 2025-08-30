-- ============================================
-- AI幻灯片助手数据库统一迁移脚本
-- 目标：将后端数据库完全向前端Prisma模型看齐
-- ============================================

-- 启用必要的扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 1. 创建文档类型枚举
CREATE TYPE document_type AS ENUM (
    'NOTE', 'DOCUMENT', 'DRAWING', 'DESIGN', 'STICKY_NOTES',
    'MIND_MAP', 'RAG', 'RESEARCH_PAPER', 'FLIPBOOK', 'PRESENTATION'
);

-- 2. 用户表（修改为CUID格式的字符串ID）
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(30) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL, -- 改为name以匹配模型
    password VARCHAR(255) NOT NULL, -- 改为password以匹配模型
    role VARCHAR(10) DEFAULT 'USER' NOT NULL, -- 添加role字段
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    is_superuser BOOLEAN DEFAULT FALSE NOT NULL,
    preferences JSONB DEFAULT '{}' NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 3. 基础文档表
CREATE TABLE IF NOT EXISTS base_documents (
    id VARCHAR(30) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    type document_type NOT NULL,
    user_id VARCHAR(30) NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    thumbnail_url TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_public BOOLEAN NOT NULL DEFAULT false,
    document_type VARCHAR(50) NOT NULL
);

-- 4. 自定义主题表
CREATE TABLE IF NOT EXISTS custom_themes (
    id VARCHAR(30) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    user_id VARCHAR(30) NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    logo_url TEXT,
    is_public BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    theme_data JSONB NOT NULL
);

-- 5. 演示文稿表（向Prisma看齐）
CREATE TABLE IF NOT EXISTS presentations (
    id VARCHAR(30) PRIMARY KEY REFERENCES base_documents (id) ON DELETE CASCADE,
    content JSONB NOT NULL,
    theme VARCHAR(100) NOT NULL DEFAULT 'default',
    image_model VARCHAR(100),
    presentation_style VARCHAR(100),
    language VARCHAR(10) DEFAULT 'en-US',
    outline TEXT [],
    template_id VARCHAR(30),
    custom_theme_id VARCHAR(30) REFERENCES custom_themes (id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 6. 收藏文档表
CREATE TABLE IF NOT EXISTS favorite_documents (
    id VARCHAR(30) PRIMARY KEY,
    document_id VARCHAR(30) NOT NULL REFERENCES base_documents (id) ON DELETE CASCADE,
    user_id VARCHAR(30) NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 7. 图片表（统一管理生成和上传的图片）
CREATE TABLE IF NOT EXISTS images (
    id VARCHAR(30) PRIMARY KEY,
    user_id VARCHAR(30) NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    prompt TEXT,
    image_url TEXT,  -- 允许为空，支持上传图片的渐进式URL设置
    prompt_hash VARCHAR(64),
    cos_key TEXT,
    cos_bucket VARCHAR(100),
    cos_region VARCHAR(50),
    source_type VARCHAR(20) NOT NULL DEFAULT 'generated',
    model_name VARCHAR(100),
    width INTEGER,
    height INTEGER,
    file_size INTEGER,
    mime_type VARCHAR(50),
    original_filename VARCHAR(255),
    description TEXT,
    tags JSONB,
    is_public BOOLEAN DEFAULT FALSE,
    storage_status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_source_type CHECK (source_type IN ('generated', 'uploaded')),
    CONSTRAINT chk_storage_status CHECK (storage_status IN ('active', 'deleted', 'archived')),
    CONSTRAINT check_cos_completeness CHECK (
        (cos_key IS NULL AND cos_bucket IS NULL AND cos_region IS NULL) OR
        (cos_key IS NOT NULL AND cos_bucket IS NOT NULL AND cos_region IS NOT NULL)
    )
);

-- 8. 创建索引
-- 用户表索引
CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);

CREATE INDEX IF NOT EXISTS idx_users_created_at ON users (created_at);

-- 基础文档表索引
CREATE INDEX IF NOT EXISTS idx_base_documents_user_id ON base_documents (user_id);

CREATE INDEX IF NOT EXISTS idx_base_documents_type ON base_documents(type);

CREATE INDEX IF NOT EXISTS idx_base_documents_created_at ON base_documents (created_at);

-- 自定义主题表索引
CREATE INDEX IF NOT EXISTS idx_custom_themes_user_id ON custom_themes (user_id);

CREATE INDEX IF NOT EXISTS idx_custom_themes_public ON custom_themes (is_public);

CREATE INDEX IF NOT EXISTS idx_custom_themes_created_at ON custom_themes (created_at);

-- 演示文稿表索引
CREATE INDEX IF NOT EXISTS idx_presentations_custom_theme ON presentations (custom_theme_id);

CREATE INDEX IF NOT EXISTS idx_presentations_template ON presentations (template_id);

CREATE INDEX IF NOT EXISTS idx_presentations_created_at ON presentations (created_at);

-- 收藏文档表索引
CREATE UNIQUE INDEX IF NOT EXISTS idx_favorite_documents_unique ON favorite_documents (document_id, user_id);

CREATE INDEX IF NOT EXISTS idx_favorite_documents_user_id ON favorite_documents (user_id);

CREATE INDEX IF NOT EXISTS idx_favorite_documents_created_at ON favorite_documents (created_at);

-- 图片表索引
CREATE INDEX IF NOT EXISTS idx_images_user_id ON images (user_id);

CREATE INDEX IF NOT EXISTS idx_images_created_at ON images (created_at);

CREATE INDEX IF NOT EXISTS idx_images_model_name ON images (model_name);

CREATE INDEX IF NOT EXISTS idx_images_user_source ON images (user_id, source_type);

CREATE INDEX IF NOT EXISTS idx_images_public ON images (is_public) WHERE is_public = TRUE;

CREATE INDEX IF NOT EXISTS idx_images_tags ON images USING GIN(tags);

CREATE INDEX IF NOT EXISTS idx_images_storage_status ON images (storage_status);

CREATE INDEX IF NOT EXISTS idx_images_prompt_hash ON images (prompt_hash);

-- COS相关索引
CREATE INDEX IF NOT EXISTS idx_images_user_prompt ON images(user_id, prompt_hash);

CREATE INDEX IF NOT EXISTS idx_images_cos_info ON images(cos_bucket, cos_region);

-- 9. 表和字段注释
-- 图片表注释
COMMENT ON TABLE images IS '图片管理表 - 支持生成和上传的图片';
COMMENT ON COLUMN images.source_type IS '图片来源类型: generated(生成), uploaded(上传)';
COMMENT ON COLUMN images.original_filename IS '用户上传图片的原始文件名';
COMMENT ON COLUMN images.description IS '用户为图片添加的描述';
COMMENT ON COLUMN images.tags IS '图片标签，JSON格式';
COMMENT ON COLUMN images.is_public IS '是否为公开图片';
COMMENT ON COLUMN images.storage_status IS '存储状态: active(活跃), deleted(已删除), archived(已归档)';