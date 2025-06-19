"""
文件上传API接口
"""

import os
import uuid
from typing import Dict, Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.deps import get_current_user, get_db
from app.models.user import User

router = APIRouter()


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """上传文件"""
    
    # 检查文件是否为空
    if file.size == 0:
        raise HTTPException(status_code=400, detail="文件不能为空")
    
    # 检查文件大小
    if file.size > settings.max_upload_size:
        raise HTTPException(status_code=413, detail="文件过大")
    
    # 检查文件类型
    if file.content_type:
        file_extension = file.filename.split(".")[-1].lower() if file.filename else ""
        allowed_extensions = settings.allowed_extensions
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件类型。支持的类型: {', '.join(allowed_extensions)}"
            )
    
    try:
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        file_extension = file.filename.split(".")[-1] if file.filename else "bin"
        unique_filename = f"{file_id}.{file_extension}"
        
        # 确保上传目录存在
        os.makedirs(settings.upload_dir, exist_ok=True)
        
        # 保存文件
        file_path = os.path.join(settings.upload_dir, unique_filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # 构建文件URL
        file_url = f"/uploads/{unique_filename}"
        
        return {
            "file_url": file_url,
            "file_name": file.filename,
            "file_size": file.size,
            "content_type": file.content_type,
            "upload_id": file_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件上传失败: {str(e)}") 