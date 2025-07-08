"""
导出相关Schema定义
"""
from datetime import datetime
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class ExportRequest(BaseModel):
    """导出请求"""
    format: str = Field(..., description="导出格式，目前支持'pptx'")
    options: Optional[Dict[str, Any]] = Field(None, description="导出选项")

    model_config = {"from_attributes": True}


class ExportTaskResponse(BaseModel):
    """导出任务响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    presentation_id: str = Field(..., description="演示文稿ID")
    format: str = Field(..., description="导出格式")
    created_at: datetime = Field(..., description="任务创建时间")

    model_config = {"from_attributes": True}


class ExportStatusResponse(BaseModel):
    """导出状态响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")  # PENDING, PROGRESS, SUCCESS, FAILURE
    progress: Optional[int] = Field(None, description="进度百分比")
    step: Optional[str] = Field(None, description="当前步骤")
    result: Optional[Dict[str, Any]] = Field(None, description="任务结果")
    error: Optional[str] = Field(None, description="错误信息")

    model_config = {"from_attributes": True}


class ExportDownloadResponse(BaseModel):
    """导出下载响应"""
    download_url: str = Field(..., description="下载链接")
    file_name: str = Field(..., description="文件名")
    file_size: int = Field(..., description="文件大小(字节)")
    expires_at: datetime = Field(..., description="链接过期时间")

    model_config = {"from_attributes": True} 