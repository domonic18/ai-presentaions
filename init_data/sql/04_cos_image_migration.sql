-- ============================================
-- COS图片管理数据库迁移脚本
-- 目标：为generated_images表添加COS存储支持
-- 创建时间：2024年
-- ============================================

-- 1. 为generated_images表添加COS相关字段
ALTER TABLE generated_images 
ADD COLUMN IF NOT EXISTS prompt_hash VARCHAR(64),
ADD COLUMN IF NOT EXISTS cos_key TEXT,
ADD COLUMN IF NOT EXISTS cos_bucket VARCHAR(100),
ADD COLUMN IF NOT EXISTS cos_region VARCHAR(50);

-- 2. 添加字段注释
COMMENT ON COLUMN generated_images.prompt_hash IS '提示词哈希值，用于快速文本匹配和去重';
COMMENT ON COLUMN generated_images.cos_key IS 'COS对象键，用于标识COS中的图片文件';
COMMENT ON COLUMN generated_images.cos_bucket IS 'COS存储桶名称';
COMMENT ON COLUMN generated_images.cos_region IS 'COS地域';

-- 3. 创建索引优化查询性能
-- 复合索引：用户ID + 提示词哈希（用于用户内快速查找）
CREATE INDEX IF NOT EXISTS idx_generated_images_user_prompt 
ON generated_images(user_id, prompt_hash);

-- 单列索引：提示词哈希（用于跨用户查找和去重）
CREATE INDEX IF NOT EXISTS idx_generated_images_prompt_hash 
ON generated_images(prompt_hash);

-- 复合索引：COS存储信息（用于COS相关查询）
CREATE INDEX IF NOT EXISTS idx_generated_images_cos_info 
ON generated_images(cos_bucket, cos_region);

-- 4. 为现有数据生成prompt_hash（可选，用于数据一致性）
-- 注意：这个更新操作可能需要较长时间，建议在低峰期执行
-- UPDATE generated_images 
-- SET prompt_hash = encode(sha256(prompt::bytea), 'hex')
-- WHERE prompt_hash IS NULL;

-- 5. 创建函数用于生成提示词哈希
CREATE OR REPLACE FUNCTION generate_prompt_hash(prompt_text TEXT, model_name TEXT, width_val INTEGER DEFAULT NULL, height_val INTEGER DEFAULT NULL)
RETURNS VARCHAR(64) AS $$
BEGIN
    -- 构建哈希输入：prompt + model_name + size (如果提供)
    DECLARE
        hash_input TEXT;
    BEGIN
        hash_input := prompt_text || '|' || model_name;
        IF width_val IS NOT NULL AND height_val IS NOT NULL THEN
            hash_input := hash_input || '|' || width_val::TEXT || 'x' || height_val::TEXT;
        END IF;
        
        -- 返回SHA256哈希值
        RETURN encode(sha256(hash_input::bytea), 'hex');
    END;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- 6. 创建触发器函数，自动更新prompt_hash
CREATE OR REPLACE FUNCTION update_prompt_hash()
RETURNS TRIGGER AS $$
BEGIN
    -- 如果prompt、model_name或尺寸发生变化，重新计算hash
    IF (NEW.prompt != OLD.prompt) OR 
       (NEW.model_name != OLD.model_name) OR
       (NEW.width != OLD.width) OR 
       (NEW.height != OLD.height) THEN
        
        NEW.prompt_hash := generate_prompt_hash(NEW.prompt, NEW.model_name, NEW.width, NEW.height);
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 7. 创建触发器，在插入或更新时自动维护prompt_hash
DROP TRIGGER IF EXISTS trigger_update_prompt_hash ON generated_images;

CREATE TRIGGER trigger_update_prompt_hash
    BEFORE INSERT OR UPDATE ON generated_images
    FOR EACH ROW
    EXECUTE FUNCTION update_prompt_hash();

-- 8. 创建视图，方便查询COS存储的图片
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
    created_at,
    -- 判断是否为COS存储的图片
    CASE 
        WHEN cos_key IS NOT NULL AND cos_bucket IS NOT NULL THEN true
        ELSE false
    END as is_cos_stored,
    -- 判断是否为本地存储的图片
    is_local_stored
FROM generated_images
WHERE cos_key IS NOT NULL OR is_local_stored = true;

-- 9. 创建统计视图，用于监控存储使用情况
CREATE OR REPLACE VIEW image_storage_stats AS
SELECT 
    COUNT(*) as total_images,
    COUNT(*) FILTER (WHERE cos_key IS NOT NULL) as cos_images_count,
    COUNT(*) FILTER (WHERE is_local_stored = true) as local_images_count,
    COUNT(*) FILTER (WHERE cos_key IS NOT NULL AND is_local_stored = true) as hybrid_images_count,
    COUNT(*) FILTER (WHERE cos_key IS NULL AND is_local_stored = false) as url_only_images_count,
    -- 按模型统计
    model_name,
    COUNT(*) as model_usage_count
FROM generated_images
GROUP BY model_name;

-- 10. 添加约束（可选，用于数据完整性）
-- 确保COS存储的图片有完整的COS信息
ALTER TABLE generated_images 
ADD CONSTRAINT check_cos_completeness 
CHECK (
    (cos_key IS NULL AND cos_bucket IS NULL AND cos_region IS NULL) OR
    (cos_key IS NOT NULL AND cos_bucket IS NOT NULL AND cos_region IS NOT NULL)
);

-- 11. 创建清理函数，用于清理无效的COS记录
CREATE OR REPLACE FUNCTION cleanup_invalid_cos_records()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    -- 删除COS信息不完整的记录
    DELETE FROM generated_images 
    WHERE (cos_key IS NOT NULL AND (cos_bucket IS NULL OR cos_region IS NULL))
       OR (cos_bucket IS NOT NULL AND (cos_key IS NULL OR cos_region IS NULL))
       OR (cos_region IS NOT NULL AND (cos_key IS NULL OR cos_bucket IS NULL));
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- 12. 创建索引使用统计视图
CREATE OR REPLACE VIEW index_usage_stats AS
SELECT 
    schemaname,
    relname as table_name,
    indexrelname as index_name,
    idx_scan as index_scans,
    idx_tup_read as tuples_read,
    idx_tup_fetch as tuples_fetched
FROM pg_stat_user_indexes
WHERE relname = 'generated_images'
ORDER BY idx_scan DESC;

-- 完成迁移
COMMENT ON SCHEMA public IS 'COS图片管理迁移完成 - 支持腾讯云COS存储和智能检索';
