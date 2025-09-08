"""
内存管理服务 - 分片存储和内存优化
"""

import threading
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from app.core.logging import get_logger

logger = get_logger(__name__)

# 单例实例
_memory_manager_instance = None
_memory_manager_lock = threading.Lock()


class MemoryManager:
    """内存管理服务 - 实现分片存储和智能内存回收"""
    
    def __init__(self, max_memory_mb: int = 100, cleanup_interval: int = 300):
        """
        初始化内存管理器
        
        Args:
            max_memory_mb: 最大内存使用限制(MB)
            cleanup_interval: 清理间隔(秒)
        """
        self._memory_store: Dict[str, Any] = {}
        self._metadata: Dict[str, Dict] = {}
        self.max_memory_bytes = max_memory_mb * 1024 * 1024
        self.cleanup_interval = cleanup_interval
        self.lock = threading.RLock()
        
        # 启动定期清理任务
        self._start_cleanup_task()
    
    def store_chunk(self, key: str, data: Any, ttl: int = 3600) -> bool:
        """
        存储数据分片
        
        Args:
            key: 数据键
            data: 要存储的数据
            ttl: 生存时间(秒)
            
        Returns:
            bool: 存储是否成功
        """
        with self.lock:
            # 检查内存限制
            data_size = self._estimate_size(data)
            if self._get_total_memory() + data_size > self.max_memory_bytes:
                logger.warning("内存不足，无法存储分片", 
                            extra_data={"key": key, "data_size": data_size})
                return False
            
            self._memory_store[key] = data
            self._metadata[key] = {
                'created_at': datetime.now(),
                'expires_at': datetime.now() + timedelta(seconds=ttl),
                'size': data_size,
                'access_count': 0
            }
            
            logger.debug("存储内存分片", 
                       extra_data={"key": key, "size": data_size, "ttl": ttl})
            return True
    
    def get_chunk(self, key: str) -> Optional[Any]:
        """获取数据分片"""
        with self.lock:
            if key not in self._memory_store:
                return None
            
            # 更新访问统计
            self._metadata[key]['access_count'] += 1
            self._metadata[key]['last_accessed'] = datetime.now()
            
            return self._memory_store[key]
    
    def has_chunk(self, key: str) -> bool:
        """检查分片是否存在"""
        with self.lock:
            return key in self._memory_store
    
    def delete_chunk(self, key: str) -> bool:
        """删除数据分片"""
        with self.lock:
            if key in self._memory_store:
                del self._memory_store[key]
                del self._metadata[key]
                # logger.debug("删除内存分片", extra_data={"key": key})
                return True
            return False
    
    def get_chunk_metadata(self, key: str) -> Optional[Dict]:
        """获取分片元数据"""
        with self.lock:
            return self._metadata.get(key)
    
    def cleanup_expired(self) -> int:
        """清理过期数据，返回清理的数量"""
        with self.lock:
            now = datetime.now()
            expired_keys = []
            
            for key, meta in self._metadata.items():
                if meta['expires_at'] < now:
                    expired_keys.append(key)
            
            for key in expired_keys:
                self.delete_chunk(key)
            
            # logger.info("清理过期内存分片", 
            #           extra_data={"cleaned_count": len(expired_keys)})
            return len(expired_keys)
    
    def get_memory_usage(self) -> Dict[str, Any]:
        """获取内存使用情况"""
        with self.lock:
            total_size = self._get_total_memory()
            return {
                'total_chunks': len(self._memory_store),
                'total_size_bytes': total_size,
                'total_size_mb': total_size / (1024 * 1024),
                'max_size_bytes': self.max_memory_bytes,
                'max_size_mb': self.max_memory_bytes / (1024 * 1024),
                'usage_percentage': (total_size / self.max_memory_bytes) * 100
            }
    
    def _get_total_memory(self) -> int:
        """计算总内存使用量"""
        return sum(meta['size'] for meta in self._metadata.values())
    
    def _estimate_size(self, data: Any) -> int:
        """估算数据大小"""
        try:
            if isinstance(data, (str, bytes)):
                return len(data)
            elif isinstance(data, (dict, list)):
                return len(str(data).encode('utf-8'))
            else:
                return len(str(data).encode('utf-8'))
        except:
            return 1024  # 默认1KB
    
    def _start_cleanup_task(self):
        """启动定期清理任务"""
        def cleanup_worker():
            while True:
                threading.Event().wait(self.cleanup_interval)
                try:
                    self.cleanup_expired()
                except Exception as e:
                    logger.error("清理任务执行失败", exception=e)
        
        thread = threading.Thread(target=cleanup_worker, daemon=True)
        thread.start()

    @classmethod
    def get_instance(cls, max_memory_mb: int = 100, cleanup_interval: int = 300) -> 'MemoryManager':
        """获取单例实例"""
        global _memory_manager_instance
        
        if _memory_manager_instance is None:
            with _memory_manager_lock:
                if _memory_manager_instance is None:
                    _memory_manager_instance = cls(max_memory_mb, cleanup_interval)
        
        return _memory_manager_instance
    
    def __len__(self) -> int:
        """获取分片数量"""
        with self.lock:
            return len(self._memory_store)
    
    def clear(self) -> None:
        """清空所有数据"""
        with self.lock:
            self._memory_store.clear()
            self._metadata.clear()
            logger.info("清空内存管理器")