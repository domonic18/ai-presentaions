from typing import List, Optional
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_model import AIModel


class AIModelRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list(self, model_type: Optional[str] = None) -> List[AIModel]:
        stmt = select(AIModel)
        if model_type:
            stmt = stmt.where(AIModel.model_type == model_type)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_name(self, name: str) -> Optional[AIModel]:
        result = await self.db.execute(select(AIModel).where(AIModel.name == name))
        return result.scalars().first()

    async def create(self, model: AIModel) -> AIModel:
        self.db.add(model)
        await self.db.commit()
        await self.db.refresh(model)
        return model

    async def update(self, name: str, data: dict) -> Optional[AIModel]:
        # 处理默认模型互斥逻辑
        if data.get("is_default") is True:
            # 获取当前要更新的模型
            current_model = await self.get_by_name(name)
            if current_model:
                # 清除同类型其他模型的默认标记
                await self.db.execute(
                    update(AIModel)
                    .where(AIModel.model_type == current_model.model_type, AIModel.name != name)
                    .values(is_default=False)
                )
        
        await self.db.execute(update(AIModel).where(AIModel.name == name).values(**data))
        await self.db.commit()
        return await self.get_by_name(name)

    async def delete(self, name: str) -> None:
        await self.db.execute(delete(AIModel).where(AIModel.name == name))
        await self.db.commit()


