-- ============================================
-- AI幻灯片助手数据库初始化数据
-- 更新：支持统一后的数据库表结构
-- ============================================

-- 1. 创建管理员用户
INSERT INTO
    users (
        id,
        email,
        full_name,
        hashed_password,
        is_active,
        is_superuser,
        preferences
    )
VALUES (
        uuid_generate_v4 (),
        'admin@ai-ppt.com',
        'AI PPT Administrator',
        '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj0wce9Ks7SM', -- password: admin123
        true,
        true,
        '{
        "language": "zh-CN",
        "theme": "default",
        "auto_save": true,
        "notification_enabled": true
    }'::jsonb
    )
ON CONFLICT (email) DO NOTHING;

-- 2. 创建测试用户
INSERT INTO
    users (
        id,
        email,
        full_name,
        hashed_password,
        is_active,
        is_superuser,
        preferences
    )
VALUES (
        uuid_generate_v4 (),
        'user@ai-ppt.com',
        'Test User',
        '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj0wce9Ks7SM', -- password: admin123
        true,
        false,
        '{
        "language": "zh-CN",
        "theme": "daktilo",
        "auto_save": true,
        "notification_enabled": false
    }'::jsonb
    )
ON CONFLICT (email) DO NOTHING;

-- 3. 创建默认自定义主题
INSERT INTO
    custom_themes (
        id,
        name,
        description,
        user_id,
        is_public,
        theme_data
    )
VALUES (
        generate_cuid (),
        'AI PPT 默认主题',
        '系统提供的默认主题，适合商务演示',
        (
            SELECT id
            FROM users
            WHERE
                email = 'admin@ai-ppt.com'
        ),
        true,
        '{
        "name": "AI PPT Default",
        "version": "1.0",
        "colors": {
            "light": {
                "primary": "#3B82F6",
                "secondary": "#64748B",
                "accent": "#60A5FA",
                "background": "#FFFFFF",
                "text": "#1F2937",
                "heading": "#111827",
                "muted": "#6B7280"
            },
            "dark": {
                "primary": "#60A5FA",
                "secondary": "#9CA3AF",
                "accent": "#93C5FD",
                "background": "#111827",
                "text": "#F9FAFB",
                "heading": "#FFFFFF",
                "muted": "#6B7280"
            }
        },
        "fonts": {
            "heading": "Inter, sans-serif",
            "body": "Inter, sans-serif"
        },
        "borderRadius": "0.5rem",
        "transitions": {
            "default": "all 0.2s ease-in-out"
        },
        "shadows": {
            "light": {
                "card": "0 1px 3px rgba(0,0,0,0.12)",
                "button": "0 2px 4px rgba(59,130,246,0.1)"
            },
            "dark": {
                "card": "0 1px 3px rgba(0,0,0,0.3)",
                "button": "0 2px 4px rgba(96,165,250,0.2)"
            }
        }
    }'::jsonb
    )
ON CONFLICT (id) DO NOTHING;

-- 4. 创建示例基础文档和演示文稿
DO $$
DECLARE
    test_user_id UUID;
    doc_id VARCHAR(30);
BEGIN
    -- 获取测试用户ID
    SELECT id INTO test_user_id FROM users WHERE email = 'user@ai-ppt.com';
    
    -- 生成文档ID
    doc_id := generate_cuid();
    
    -- 创建基础文档记录
    INSERT INTO base_documents (
        id,
        title,
        type,
        user_id,
        is_public,
        document_type
    ) VALUES (
        doc_id,
        'AI PPT 示例演示文稿',
        'PRESENTATION',
        test_user_id,
        true,
        'PRESENTATION'
    );
    
    -- 创建演示文稿内容
    INSERT INTO presentations (
        id,
        content,
        theme,
        language,
        outline
    ) VALUES (
        doc_id,
        '{
            "slides": [
                {
                    "id": "slide-1",
                    "type": "title",
                    "content": {
                        "title": "欢迎使用 AI PPT 助手",
                        "subtitle": "智能幻灯片生成系统"
                    }
                },
                {
                    "id": "slide-2", 
                    "type": "content",
                    "content": {
                        "title": "主要功能",
                        "items": [
                            "AI 智能生成幻灯片内容",
                            "丰富的主题和模板",
                            "实时协作编辑",
                            "多媒体内容支持"
                        ]
                    }
                }
            ],
            "metadata": {
                "version": "1.0",
                "createdBy": "AI PPT System"
            }
        }'::jsonb,
        'daktilo',
        'zh-CN',
        ARRAY['欢迎', '功能介绍', '开始使用']
    );
END $$;