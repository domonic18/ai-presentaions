-- ============================================
-- AI幻灯片助手数据库函数定义
-- 更新：支持统一后的数据库表结构
-- ============================================

-- 1. 更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 2. 为用户表应用更新时间触发器
DROP TRIGGER IF EXISTS update_users_updated_at ON users;

CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 3. 为基础文档表应用更新时间触发器
DROP TRIGGER IF EXISTS update_base_documents_updated_at ON base_documents;

CREATE TRIGGER update_base_documents_updated_at 
    BEFORE UPDATE ON base_documents 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 4. 为自定义主题表应用更新时间触发器
DROP TRIGGER IF EXISTS update_custom_themes_updated_at ON custom_themes;

CREATE TRIGGER update_custom_themes_updated_at 
    BEFORE UPDATE ON custom_themes 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 5. 为图片表应用更新时间触发器
DROP TRIGGER IF EXISTS update_images_updated_at ON images;

CREATE TRIGGER update_images_updated_at 
    BEFORE UPDATE ON images 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 6. CUID生成函数（用于前端兼容）
CREATE OR REPLACE FUNCTION generate_cuid() 
RETURNS TEXT AS $$
DECLARE
    timestamp_part TEXT;
    random_part TEXT;
    counter_part TEXT;
BEGIN
    -- 生成时间戳部分（简化版）
    timestamp_part := encode(decode(to_hex(extract(epoch from now())::bigint), 'hex'), 'base64');
    timestamp_part := translate(timestamp_part, '+/=', '');
    timestamp_part := substring(timestamp_part from 1 for 8);
    
    -- 生成随机部分
    random_part := encode(gen_random_bytes(12), 'base64');
    random_part := translate(random_part, '+/=', '');
    random_part := substring(random_part from 1 for 16);
    
    -- 生成计数器部分（简化为随机）
    counter_part := encode(gen_random_bytes(2), 'base64');
    counter_part := translate(counter_part, '+/=', '');
    counter_part := substring(counter_part from 1 for 4);
    
    RETURN 'c' || timestamp_part || random_part || counter_part;
END;
$$ LANGUAGE plpgsql;

-- 7. COS相关函数：生成提示词哈希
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

-- 8. COS相关函数：更新prompt_hash触发器函数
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

-- 9. COS相关函数：清理无效的COS记录
CREATE OR REPLACE FUNCTION cleanup_invalid_cos_records()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    -- 删除COS信息不完整的记录
    DELETE FROM images 
    WHERE (cos_key IS NOT NULL AND (cos_bucket IS NULL OR cos_region IS NULL))
       OR (cos_bucket IS NOT NULL AND (cos_key IS NULL OR cos_region IS NULL))
       OR (cos_region IS NOT NULL AND (cos_key IS NULL OR cos_bucket IS NULL));
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- 10. 为图片表应用prompt_hash触发器
DROP TRIGGER IF EXISTS trigger_update_prompt_hash ON images;

CREATE TRIGGER trigger_update_prompt_hash
    BEFORE INSERT OR UPDATE ON images
    FOR EACH ROW
    EXECUTE FUNCTION update_prompt_hash();

-- ============================================
-- 图片管理相关函数
-- ============================================

-- 批量更新图片存储状态
CREATE OR REPLACE FUNCTION update_image_storage_status(
    p_image_ids VARCHAR(30)[],
    p_new_status VARCHAR(20)
) RETURNS INTEGER AS $$
DECLARE
    updated_count INTEGER;
BEGIN
    -- 验证状态值
    IF p_new_status NOT IN ('active', 'deleted', 'archived') THEN
        RAISE EXCEPTION '无效的存储状态: %', p_new_status;
    END IF;
    
    -- 更新状态
    UPDATE images 
    SET storage_status = p_new_status,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = ANY(p_image_ids)
      AND storage_status != p_new_status;
    
    GET DIAGNOSTICS updated_count = ROW_COUNT;
    
    RETURN updated_count;
END;
$$ LANGUAGE plpgsql;

-- 自动更新updated_at字段的触发器函数
CREATE OR REPLACE FUNCTION update_images_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 创建图片表更新触发器
DROP TRIGGER IF EXISTS trigger_update_images_updated_at ON images;
CREATE TRIGGER trigger_update_images_updated_at
    BEFORE UPDATE ON images
    FOR EACH ROW
    EXECUTE FUNCTION update_images_updated_at();

-- 图片访问状态视图
CREATE OR REPLACE VIEW active_images AS
SELECT 
    id,
    user_id,
    prompt,
    image_url,
    source_type,
    model_name,
    width,
    height,
    file_size,
    mime_type,
    original_filename,
    description,
    tags,
    is_public,
    storage_status,
    created_at,
    -- 计算字段：图片访问URL类型
    CASE 
        WHEN cos_key IS NOT NULL THEN 'cos_presigned'
        WHEN image_url IS NOT NULL AND image_url != '' THEN 'direct_url'
        ELSE 'no_access'
    END as access_type,
    -- 计算字段：是否为有效图片
    CASE 
        WHEN storage_status = 'active' AND 
             (cos_key IS NOT NULL OR (image_url IS NOT NULL AND image_url != ''))
        THEN true
        ELSE false
    END as is_accessible
FROM images
WHERE storage_status = 'active';

-- 添加函数和视图注释
COMMENT ON FUNCTION update_image_storage_status IS '批量更新图片存储状态';
COMMENT ON FUNCTION update_images_updated_at IS '自动更新图片updated_at字段';
COMMENT ON VIEW active_images IS '活跃图片视图 - 提供图片访问状态和类型信息';