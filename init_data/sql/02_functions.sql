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

-- 5. 为生成图片表应用更新时间触发器
DROP TRIGGER IF EXISTS update_generated_images_updated_at ON generated_images;

CREATE TRIGGER update_generated_images_updated_at 
    BEFORE UPDATE ON generated_images 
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