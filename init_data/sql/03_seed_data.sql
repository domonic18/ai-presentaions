-- AI幻灯片助手基础数据初始化
-- 插入一些测试数据和默认配置

-- 创建测试用户（仅在开发环境中）
-- 密码为 'testpassword' 的bcrypt哈希值
INSERT INTO users (email, full_name, hashed_password, preferences) 
VALUES (
    'test@example.com',
    '测试用户',
    '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW',
    '{
        "default_theme": "professional",
        "ai_models": {
            "text_model": "GPT-4o",
            "image_model": "DALL-E-3"
        }
    }'::jsonb
) ON CONFLICT (email) DO NOTHING;

-- 创建示例演示文稿
INSERT INTO presentations (title, description, theme_settings, is_public, owner_id)
SELECT 
    '示例演示文稿',
    '这是一个演示文稿的示例，展示了系统的基本功能。',
    '{
        "name": "默认主题",
        "colors": {
            "primary": "#4339e6",
            "secondary": "#f5f7fb",
            "text": "#1a1a1a",
            "background": "#ffffff"
        },
        "fonts": {
            "heading": "Microsoft YaHei",
            "body": "Microsoft YaHei"
        }
    }'::jsonb,
    true,
    u.id
FROM users u 
WHERE u.email = 'test@example.com'
ON CONFLICT DO NOTHING;