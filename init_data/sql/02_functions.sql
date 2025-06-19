-- AI幻灯片助手数据库函数和触发器
-- 自动更新updated_at字段

-- 创建更新时间戳函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为用户表创建触发器
DROP TRIGGER IF EXISTS update_users_updated_at ON users;

CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- 为演示文稿表创建触发器
DROP TRIGGER IF EXISTS update_presentations_updated_at ON presentations;

CREATE TRIGGER update_presentations_updated_at 
    BEFORE UPDATE ON presentations 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- 为幻灯片表创建触发器
DROP TRIGGER IF EXISTS update_slides_updated_at ON slides;

CREATE TRIGGER update_slides_updated_at 
    BEFORE UPDATE ON slides 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();