"""
MLflow集成模块 - 简化版本
提供MLflow自动记录和跟踪功能，专注于AI模型调用追踪
支持MLflow Tracking和Tracing功能
"""

import os
import mlflow
import requests
from packaging.version import Version
from typing import Optional, Dict, Any
from enum import Enum

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class SpanType(str, Enum):
    """MLflow Span类型定义"""
    CHAIN = "CHAIN"
    LLM = "LLM"
    PARSER = "PARSER"
    TOOL = "TOOL"
    RETRIEVER = "RETRIEVER"
    EMBEDDING = "EMBEDDING"


class MLflowTracker:
    """MLflow跟踪器 - 简化版本，专注于核心功能"""
    
    def __init__(self):
        self.is_initialized = False
        self.autolog_enabled = False
        self.tracing_enabled = False
        self.retry_count = 0
        self.retry_limit = 3
        self._ensure_clean_state()
        
    def initialize(self):
        """初始化MLflow"""
        if self.is_initialized:
            return
            
        # 检查是否启用MLflow
        if not settings.enable_mlflow:
            logger.info("MLflow跟踪已被禁用")
            return
            
        try:
            # 快速探测 Tracking Server 是否可达
            if not self._is_tracking_server_reachable():
                self.retry_count += 1
                if self.retry_count >= self.retry_limit:
                    logger.warning("MLflow服务不可达，跳过初始化")
                    return
                else:
                    logger.warning("MLflow服务不可达，稍后重试")
                    return
            
            # 检查MLflow版本
            if Version(mlflow.__version__) < Version("2.15.1"):
                logger.warning(f"MLflow版本过低: {mlflow.__version__}, 需要2.15.1+")
            
            # 设置MLflow跟踪URI
            mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
            
            # 设置实验
            try:
                experiment = mlflow.get_experiment_by_name(settings.mlflow_experiment_name)
                if experiment is None:
                    mlflow.create_experiment(settings.mlflow_experiment_name)
                mlflow.set_experiment(settings.mlflow_experiment_name)
            except Exception:
                logger.warning("MLflow实验设置失败，继续初始化")
            
            # 启用Tracing功能
            self._enable_tracing()
            
            self.is_initialized = True
            self.retry_count = 0
            logger.info(f"MLflow初始化成功: {settings.mlflow_tracking_uri}")
            
        except Exception as e:
            self.retry_count += 1
            logger.error(f"MLflow初始化失败: {e}")
    
    def _enable_tracing(self):
        """启用MLflow Tracing功能"""
        try:
            if Version(mlflow.__version__) >= Version("2.15.1"):
                self.tracing_enabled = True
                logger.info(f"MLflow Tracing已启用: {mlflow.__version__}")
            else:
                logger.warning(f"MLflow版本不支持Tracing: {mlflow.__version__}")
        except Exception as e:
            logger.error(f"启用MLflow Tracing失败: {e}")

    def _is_tracking_server_reachable(self) -> bool:
        """快速探测 MLflow Tracking Server 是否可达"""
        try:
            base = settings.mlflow_tracking_uri.rstrip('/')
            url = f"{base}/api/2.0/mlflow/experiments/list"
            resp = requests.get(url, timeout=2)
            return resp.status_code < 500
        except Exception:
            return False
    
    def enable_openai_autolog(self):
        """启用OpenAI自动记录"""
        if not self.is_initialized:
            self.initialize()
            
        if not self.is_initialized:
            logger.warning("MLflow未初始化，无法启用OpenAI自动记录")
            return False
            
        try:
            mlflow.openai.autolog()
            self.autolog_enabled = True
            logger.info("OpenAI自动记录已启用")
            return True
            
        except Exception as e:
            logger.error(f"启用OpenAI自动记录失败: {e}")
            return False
    
    def start_run(self, run_name: Optional[str] = None, tags: Optional[Dict[str, Any]] = None, nested: bool = False):
        """开始MLflow运行"""
        if not self.is_initialized:
            self.initialize()
            
        if not self.is_initialized:
            return None
            
        try:
            if self.is_run_active() and not nested:
                nested = True
            
            run = mlflow.start_run(run_name=run_name, tags=tags, nested=nested)
            logger.info(f"开始MLflow运行: {run.info.run_id}")
            return run
        except Exception as e:
            logger.error(f"开始MLflow运行失败: {e}")
            return None
    
    def end_run(self):
        """结束MLflow运行"""
        try:
            mlflow.end_run()
            logger.info("结束MLflow运行")
        except Exception as e:
            logger.error(f"结束MLflow运行失败: {e}")
    
    def log_params(self, params: Dict[str, Any]):
        """记录参数"""
        if not self.is_initialized:
            return
            
        try:
            mlflow.log_params(params)
        except Exception as e:
            logger.error(f"记录MLflow参数失败: {e}")
    
    def log_metrics(self, metrics: Dict[str, float]):
        """记录指标"""
        if not self.is_initialized:
            return
            
        try:
            mlflow.log_metrics(metrics)
        except Exception as e:
            logger.error(f"记录MLflow指标失败: {e}")
    
    def log_tags(self, tags: Dict[str, str]):
        """记录标签"""
        if not self.is_initialized:
            return
            
        try:
            mlflow.set_tags(tags)
        except Exception as e:
            logger.error(f"记录MLflow标签失败: {e}")
    
    def is_autolog_enabled(self) -> bool:
        """检查自动记录是否已启用"""
        return self.autolog_enabled
    
    def get_active_run(self):
        """获取当前活跃的MLflow运行"""
        try:
            return mlflow.active_run()
        except Exception:
            return None
    
    def _ensure_clean_state(self):
        """确保MLflow处于干净状态"""
        try:
            active_run = mlflow.active_run()
            if active_run:
                mlflow.end_run()
        except Exception:
            pass
    
    def is_run_active(self) -> bool:
        """检查是否有活跃的MLflow运行"""
        return self.get_active_run() is not None
    
    def start_nested_run(self, run_name: Optional[str] = None, tags: Optional[Dict[str, Any]] = None):
        """启动嵌套运行"""
        if not self.is_initialized:
            self.initialize()
            
        if not self.is_initialized:
            return None
            
        try:
            run = mlflow.start_run(run_name=run_name, tags=tags, nested=True)
            return run
        except Exception as e:
            try:
                if self.is_run_active():
                    return None
                else:
                    return mlflow.start_run(run_name=run_name, tags=tags, nested=False)
            except Exception:
                return None


# 全局MLflow跟踪器实例
mlflow_tracker = MLflowTracker()


def get_mlflow_tracker() -> MLflowTracker:
    """获取MLflow跟踪器实例"""
    return mlflow_tracker


def ensure_mlflow_initialized():
    """确保MLflow已初始化并启用自动记录"""
    tracker = get_mlflow_tracker()
    if not tracker.is_initialized:
        tracker.initialize()
    if tracker.is_initialized and not tracker.is_autolog_enabled():
        tracker.enable_openai_autolog()
    return tracker.is_initialized and tracker.autolog_enabled 