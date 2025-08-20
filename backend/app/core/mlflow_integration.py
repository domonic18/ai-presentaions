"""
MLflow集成模块
提供MLflow自动记录和跟踪功能，专门用于记录AI模型调用
支持MLflow Tracking和MLflow Tracing功能
"""

import os
import mlflow
import time
import requests
from packaging.version import Version
from typing import Optional, Dict, Any

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class MLflowTracker:
    """MLflow跟踪器 - 同时支持Tracking和Tracing"""
    
    def __init__(self):
        self.is_initialized = False
        self.autolog_enabled = False
        self.tracing_enabled = False
        self.connection_attempts = 0
        self.max_connection_attempts = getattr(settings, 'mlflow_max_retries', 3)  # 从配置读取最大重试次数
        self.connection_timeout = getattr(settings, 'mlflow_connection_timeout', 5)  # 从配置读取连接超时时间
        self.last_connection_attempt = 0
        self.connection_cooldown = 60  # 连接失败后的冷却时间（秒）
        self._ensure_clean_state()
        
    def _test_mlflow_connection(self, tracking_uri: str) -> bool:
        """测试MLflow连接是否可用"""
        try:
            # 使用requests测试连接，设置超时
            response = requests.get(
                f"{tracking_uri}/health", 
                timeout=self.connection_timeout,
                headers={"User-Agent": "AI-PPT-Backend/1.0"}
            )
            return response.status_code == 200
        except Exception as e:
            logger.debug(
                message="MLflow连接测试失败",
                extra_data={"tracking_uri": tracking_uri, "error": str(e)},
                operation="mlflow_connection_test_failed"
            )
            return False
    
    def _should_attempt_connection(self) -> bool:
        """判断是否应该尝试连接"""
        current_time = time.time()
        
        # 如果超过最大尝试次数，进入冷却期
        if self.connection_attempts >= self.max_connection_attempts:
            if current_time - self.last_connection_attempt < self.connection_cooldown:
                return False
            else:
                # 冷却期结束，重置计数器
                self.connection_attempts = 0
                logger.info(
                    message="MLflow连接冷却期结束，重新尝试连接",
                    operation="mlflow_connection_cooldown_reset"
                )
        
        return True
        
    def initialize(self):
        """初始化MLflow"""
        if self.is_initialized:
            return
            
        # 检查是否启用MLflow
        if not settings.enable_mlflow:
            logger.info(
                message="MLflow跟踪已被禁用",
                extra_data={"enable_mlflow": settings.enable_mlflow},
                operation="mlflow_disabled"
            )
            return
            
        # 检查是否应该尝试连接
        if not self._should_attempt_connection():
            logger.info(
                message="MLflow连接在冷却期内，跳过初始化",
                extra_data={
                    "connection_attempts": self.connection_attempts,
                    "cooldown_remaining": self.connection_cooldown - (time.time() - self.last_connection_attempt)
                },
                operation="mlflow_connection_cooldown"
            )
            return
            
        self.connection_attempts += 1
        self.last_connection_attempt = time.time()
        
        try:
            # 检查MLflow版本
            if Version(mlflow.__version__) < Version("2.15.1"):
                logger.warning(
                    message="MLflow版本过低，部分功能可能不可用",
                    extra_data={"current_version": mlflow.__version__, "required_version": "2.15.1"},
                    operation="mlflow_version_check"
                )
            
            # 测试MLflow连接
            if not self._test_mlflow_connection(settings.mlflow_tracking_uri):
                logger.warning(
                    message="MLflow服务不可用，跳过初始化",
                    extra_data={
                        "tracking_uri": settings.mlflow_tracking_uri,
                        "connection_attempts": self.connection_attempts,
                        "max_attempts": self.max_connection_attempts
                    },
                    operation="mlflow_connection_unavailable"
                )
                return
            
            # 设置MLflow跟踪URI
            mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
            
            # 设置实验
            try:
                experiment = mlflow.get_experiment_by_name(settings.mlflow_experiment_name)
                if experiment is None:
                    experiment_id = mlflow.create_experiment(settings.mlflow_experiment_name)
                    logger.info(
                        message="创建MLflow实验",
                        extra_data={"experiment_name": settings.mlflow_experiment_name, "experiment_id": experiment_id},
                        operation="mlflow_experiment_create"
                    )
                else:
                    experiment_id = experiment.experiment_id
                    logger.info(
                        message="使用现有MLflow实验",
                        extra_data={"experiment_name": settings.mlflow_experiment_name, "experiment_id": experiment_id},
                        operation="mlflow_experiment_reuse"
                    )
                
                mlflow.set_experiment(settings.mlflow_experiment_name)
                
            except Exception as e:
                logger.error(
                    message="MLflow实验设置失败",
                    operation="mlflow_experiment_error",
                    exception=e
                )
                return
            
            # 启用Tracing功能
            self._enable_tracing()
            
            self.is_initialized = True
            # 连接成功，重置计数器
            self.connection_attempts = 0
            logger.info(
                message="MLflow初始化成功",
                extra_data={
                    "tracking_uri": settings.mlflow_tracking_uri,
                    "tracing_enabled": self.tracing_enabled
                },
                operation="mlflow_init_success"
            )
            
        except Exception as e:
            logger.error(
                message="MLflow初始化失败",
                extra_data={
                    "connection_attempts": self.connection_attempts,
                    "max_attempts": self.max_connection_attempts,
                    "error": str(e)
                },
                operation="mlflow_init_error",
                exception=e
            )
            
            # 如果达到最大尝试次数，记录警告并进入冷却期
            if self.connection_attempts >= self.max_connection_attempts:
                logger.warning(
                    message="MLflow连接失败次数达到上限，进入冷却期",
                    extra_data={
                        "connection_attempts": self.connection_attempts,
                        "max_attempts": self.max_connection_attempts,
                        "cooldown_duration": self.connection_cooldown,
                        "tracking_uri": settings.mlflow_tracking_uri
                    },
                    operation="mlflow_connection_max_attempts_reached"
                )
    
    def _enable_tracing(self):
        """启用MLflow Tracing功能"""
        try:
            # 检查MLflow版本是否支持Tracing
            if Version(mlflow.__version__) >= Version("2.15.1"):
                # 启用MLflow Tracing (这里不需要显式调用，@mlflow.trace装饰器会自动工作)
                self.tracing_enabled = True
                logger.info(
                    message="MLflow Tracing功能已启用",
                    extra_data={"mlflow_version": mlflow.__version__},
                    operation="mlflow_tracing_enabled"
                )
            else:
                logger.warning(
                    message="MLflow版本不支持Tracing功能",
                    extra_data={"current_version": mlflow.__version__, "required_version": "2.15.1"},
                    operation="mlflow_tracing_not_supported"
                )
        except Exception as e:
            logger.error(
                message="启用MLflow Tracing失败",
                operation="mlflow_tracing_error",
                exception=e
            )
    
    def enable_openai_autolog(self):
        """启用OpenAI自动记录"""
        if not self.is_initialized:
            self.initialize()
            
        if not self.is_initialized:
            logger.warning(
                message="MLflow未初始化，无法启用OpenAI自动记录",
                operation="mlflow_autolog_skip"
            )
            return False
            
        try:
            # 启用OpenAI自动记录
            mlflow.openai.autolog()
            self.autolog_enabled = True
            
            logger.info(
                message="OpenAI自动记录已启用",
                operation="mlflow_openai_autolog_enabled"
            )
            return True
            
        except Exception as e:
            logger.error(
                message="启用OpenAI自动记录失败",
                operation="mlflow_autolog_error",
                exception=e
            )
            return False
    
    def start_run(self, run_name: Optional[str] = None, tags: Optional[Dict[str, Any]] = None, nested: bool = False):
        """开始MLflow运行（用于Tracking）"""
        if not self.is_initialized:
            self.initialize()
            
        if not self.is_initialized:
            return None
            
        try:
            # 如果已有活跃运行且不是嵌套运行，则启动嵌套运行
            if self.is_run_active() and not nested:
                logger.info(
                    message="检测到活跃的MLflow运行，启动嵌套运行",
                    extra_data={"run_name": run_name},
                    operation="mlflow_nested_run_start"
                )
                nested = True
            
            run = mlflow.start_run(run_name=run_name, tags=tags, nested=nested)
            logger.info(
                message="开始MLflow运行",
                extra_data={
                    "run_id": run.info.run_id, 
                    "run_name": run_name,
                    "nested": nested
                },
                operation="mlflow_run_start"
            )
            return run
        except Exception as e:
            logger.error(
                message="开始MLflow运行失败",
                operation="mlflow_run_start_error",
                exception=e
            )
            return None
    
    def end_run(self):
        """结束MLflow运行"""
        try:
            mlflow.end_run()
            logger.info(
                message="结束MLflow运行",
                operation="mlflow_run_end"
            )
        except Exception as e:
            logger.error(
                message="结束MLflow运行失败",
                operation="mlflow_run_end_error",
                exception=e
            )
    
    def log_params(self, params: Dict[str, Any]):
        """记录参数"""
        if not self.is_initialized:
            return
            
        try:
            mlflow.log_params(params)
            logger.debug(
                message="记录MLflow参数",
                extra_data={"params": params},
                operation="mlflow_log_params"
            )
        except Exception as e:
            logger.error(
                message="记录MLflow参数失败",
                operation="mlflow_log_params_error",
                exception=e
            )
    
    def log_metrics(self, metrics: Dict[str, float]):
        """记录指标"""
        if not self.is_initialized:
            return
            
        try:
            mlflow.log_metrics(metrics)
            logger.debug(
                message="记录MLflow指标",
                extra_data={"metrics": metrics},
                operation="mlflow_log_metrics"
            )
        except Exception as e:
            logger.error(
                message="记录MLflow指标失败",
                operation="mlflow_log_metrics_error",
                exception=e
            )
    
    def log_tags(self, tags: Dict[str, str]):
        """记录标签"""
        if not self.is_initialized:
            return
            
        try:
            mlflow.set_tags(tags)
            logger.debug(
                message="记录MLflow标签",
                extra_data={"tags": tags},
                operation="mlflow_log_tags"
            )
        except Exception as e:
            logger.error(
                message="记录MLflow标签失败",
                operation="mlflow_log_tags_error",
                exception=e
            )
    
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
        """确保MLflow处于干净状态，结束任何未关闭的运行"""
        try:
            # 检查是否有活跃的运行
            active_run = mlflow.active_run()
            if active_run:
                logger.warning(
                    message="检测到未关闭的MLflow运行，正在清理",
                    extra_data={"run_id": active_run.info.run_id},
                    operation="mlflow_cleanup_active_run"
                )
                mlflow.end_run()
        except Exception as e:
            # 忽略清理过程中的错误
            logger.warning(
                message="MLflow状态清理时出现错误，将忽略",
                extra_data={"error": str(e)},
                operation="mlflow_cleanup_error"
            )
    
    def is_run_active(self) -> bool:
        """检查是否有活跃的MLflow运行"""
        return self.get_active_run() is not None
    
    def start_nested_run(self, run_name: Optional[str] = None, tags: Optional[Dict[str, Any]] = None):
        """安全地启动嵌套运行，如果没有父运行则启动普通运行"""
        if not self.is_initialized:
            self.initialize()
            
        if not self.is_initialized:
            return None
            
        try:
            # 总是尝试启动嵌套运行，MLflow会自动处理是否需要嵌套
            run = mlflow.start_run(run_name=run_name, tags=tags, nested=True)
            logger.info(
                message="启动嵌套MLflow运行",
                extra_data={
                    "run_id": run.info.run_id, 
                    "run_name": run_name
                },
                operation="mlflow_nested_run_start"
            )
            return run
        except Exception as e:
            # 如果嵌套失败，尝试普通运行
            try:
                if self.is_run_active():
                    logger.warning(
                        message="嵌套运行失败，跳过MLflow记录",
                        extra_data={"error": str(e)},
                        operation="mlflow_nested_run_skip"
                    )
                    return None
                else:
                    run = mlflow.start_run(run_name=run_name, tags=tags, nested=False)
                    logger.info(
                        message="启动普通MLflow运行",
                        extra_data={
                            "run_id": run.info.run_id, 
                            "run_name": run_name
                        },
                        operation="mlflow_normal_run_start"
                    )
                    return run
            except Exception as e2:
                logger.error(
                    message="启动MLflow运行完全失败",
                    operation="mlflow_run_start_complete_failure",
                    exception=e2
                )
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