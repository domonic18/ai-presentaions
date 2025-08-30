-- ============================================
-- AI幻灯片助手数据库初始化数据
-- 更新：支持统一后的数据库表结构
-- ============================================

-- 1. 创建管理员用户
INSERT INTO
    users (
        id,
        email,
        name,
        password,
        is_active,
        is_superuser,
        preferences
    )
VALUES (
        generate_cuid (),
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
        name,
        password,
        is_active,
        is_superuser,
        preferences
    )
VALUES (
        generate_cuid (),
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
    test_user_id VARCHAR(30);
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

-- 5. 创建COS相关视图
-- 视图：方便查询COS存储的图片
CREATE OR REPLACE VIEW cos_images_view AS
SELECT 
    id,
    user_id,
    prompt,
    prompt_hash,
    cos_key,
    cos_bucket,
    cos_region,
    model_name,
    width,
    height,
    file_size,
    mime_type,
    source_type,
    storage_status,
    created_at,
    -- 判断是否为COS存储的图片
    CASE 
        WHEN cos_key IS NOT NULL AND cos_bucket IS NOT NULL THEN true
        ELSE false
    END as is_cos_stored
FROM images
WHERE cos_key IS NOT NULL;

-- 视图：用于监控存储使用情况
CREATE OR REPLACE VIEW image_storage_stats AS
SELECT 
    COUNT(*) as total_images,
    COUNT(*) FILTER (WHERE cos_key IS NOT NULL) as cos_images_count,
    COUNT(*) FILTER (WHERE source_type = 'uploaded') as uploaded_images_count,
    COUNT(*) FILTER (WHERE source_type = 'generated') as generated_images_count,
    COUNT(*) FILTER (WHERE storage_status = 'active') as active_images_count,
    COUNT(*) FILTER (WHERE storage_status = 'deleted') as deleted_images_count,
    COUNT(*) FILTER (WHERE storage_status = 'archived') as archived_images_count,
    -- 按模型统计
    model_name,
    COUNT(*) as model_usage_count
FROM images
GROUP BY model_name;

-- 视图：索引使用统计
CREATE OR REPLACE VIEW index_usage_stats AS
SELECT 
    schemaname,
    relname as table_name,
    indexrelname as index_name,
    idx_scan as index_scans,
    idx_tup_read as tuples_read,
    idx_tup_fetch as tuples_fetched
FROM pg_stat_user_indexes
WHERE relname = 'images'
ORDER BY idx_scan DESC;

-- ============================================
-- 图片表数据初始化修复
-- ============================================

-- 为现有的COS图片生成公开URL（如果image_url为空）
UPDATE images 
SET image_url = CASE 
    WHEN cos_key IS NOT NULL AND cos_bucket IS NOT NULL AND cos_region IS NOT NULL 
    THEN 'https://' || cos_bucket || '.cos.' || cos_region || '.myqcloud.com/' || cos_key
    ELSE image_url
END
WHERE (image_url = '' OR image_url IS NULL)
  AND cos_key IS NOT NULL 
  AND cos_bucket IS NOT NULL 
  AND cos_region IS NOT NULL;

-- 确保source_type字段有默认值
UPDATE images 
SET source_type = 'generated' 
WHERE source_type IS NULL;

-- 验证图片表初始化结果
DO $$
DECLARE
    total_images INTEGER;
    active_images INTEGER;
    uploaded_images INTEGER;
    generated_images INTEGER;
    url_images INTEGER;
BEGIN
    -- 统计总数
    SELECT COUNT(*) INTO total_images FROM images;
    
    -- 统计活跃图片
    SELECT COUNT(*) INTO active_images FROM images WHERE storage_status = 'active';
    
    -- 统计上传图片
    SELECT COUNT(*) INTO uploaded_images FROM images WHERE source_type = 'uploaded';
    
    -- 统计生成图片
    SELECT COUNT(*) INTO generated_images FROM images WHERE source_type = 'generated';
    
    -- 统计有URL的图片
    SELECT COUNT(*) INTO url_images FROM images WHERE image_url IS NOT NULL AND image_url != '';
    
    -- 输出统计结果
    RAISE NOTICE '图片表初始化完成:';
    RAISE NOTICE '总图片数: %', total_images;
    RAISE NOTICE '活跃图片数: %', active_images;
    RAISE NOTICE '上传图片数: %', uploaded_images;
    RAISE NOTICE '生成图片数: %', generated_images;
    RAISE NOTICE '有URL的图片数: %', url_images;
END $$;