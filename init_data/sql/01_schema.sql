-- AI幻灯片助手数据库初始化脚本
-- 创建数据库结构

-- 启用UUID扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4 (),
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    is_superuser BOOLEAN DEFAULT FALSE NOT NULL,
    preferences JSONB DEFAULT '{}' NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 演示文稿表
CREATE TABLE IF NOT EXISTS presentations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4 (),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    theme_id VARCHAR(100),
    theme_settings JSONB DEFAULT '{}' NOT NULL,
    is_public BOOLEAN DEFAULT FALSE NOT NULL,
    is_template BOOLEAN DEFAULT FALSE NOT NULL,
    user_id UUID NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 幻灯片页面表
CREATE TABLE IF NOT EXISTS slides (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4 (),
    slide_index INTEGER NOT NULL,
    layout_type INTEGER DEFAULT 1 NOT NULL,
    content JSONB DEFAULT '{}' NOT NULL,
    styles JSONB DEFAULT '{}' NOT NULL,
    presentation_id UUID NOT NULL REFERENCES presentations (id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);

CREATE INDEX IF NOT EXISTS idx_users_created_at ON users (created_at);

CREATE INDEX IF NOT EXISTS idx_presentations_user_id ON presentations (user_id);

CREATE INDEX IF NOT EXISTS idx_presentations_title ON presentations (title);

CREATE INDEX IF NOT EXISTS idx_presentations_created_at ON presentations (created_at);

CREATE INDEX IF NOT EXISTS idx_presentations_updated_at ON presentations (updated_at);

CREATE INDEX IF NOT EXISTS idx_slides_presentation_id ON slides (presentation_id);

CREATE INDEX IF NOT EXISTS idx_slides_index ON slides (slide_index);

CREATE INDEX IF NOT EXISTS idx_slides_created_at ON slides (created_at);