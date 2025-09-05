# 演示文稿流式生成重构方案 v0.2

## 1. 架构设计概述

### 1.1 设计目标
- **用户体验优先**: 实现骨架屏 → 内容填充 → 图片加载的渐进式体验
- **性能优化**: 减少数据库写入频率，批量更新
- **代码清晰**: 高内聚低耦合的代码组织结构
- **可维护性**: 清晰的架构边界和职责划分

### 1.2 整体架构框架

```mermaid
flowchart TD
    subgraph Frontend [前端应用]
        A[用户点击生成] --> B[创建骨架屏]
        B --> C[建立SSE连接]
        C --> D[处理流式事件]
        D --> E[更新UI状态]
        E --> F[批量保存]
    end
    
    subgraph Backend [后端服务]
        G[SSE端点] --> H[PresentationStreamService]
        H --> I[阶段1: 内容生成]
        H --> J[阶段2: 图片生成]
        H --> K[阶段3: 完成处理]
        I --> L[流式输出内容]
        J --> M[批量图片处理]
        K --> N[单次数据库更新]
    end
    
    C -.-> G
    L -.-> D
    M -.-> D
```

## 2. 数据存储设计

### 2.1 数据库模型优化

```python
# 演示文稿模型 (backend/app/models/presentation.py)
class Presentation(Base):
    __tablename__ = "presentations"
    
    id = Column(String, primary_key=True, default=generate_cuid)
    title = Column(String, nullable=False)
    content = Column(JSON, default=dict)  # 存储完整的演示文稿内容
    status = Column(String, default="draft")  # draft, generating, completed, failed
    generation_progress = Column(Integer, default=0)  # 0-100
    image_generation_status = Column(String, default="pending")  # pending, generating, completed
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 新增字段用于跟踪生成状态
    slides_generated = Column(Integer, default=0)
    total_slides = Column(Integer, default=0)
    last_stream_event = Column(DateTime)
```

### 2.2 事件数据格式

```json
{
  "event": "slide_content",
  "data": {
    "slide_index": 0,
    "content_type": "title",  // title, content, image_prompt
    "content": "幻灯片标题",
    "progress": 25
  }
}

{
  "event": "image_ready", 
  "data": {
    "slide_index": 0,
    "image_url": "https://cos.example.com/image.jpg",
    "cos_key": "images/2024/01/abc123.jpg"
  }
}

{
  "event": "generation_complete",
  "data": {
    "presentation_id": "pres_abc123",
    "total_slides": 10,
    "generated_slides": 10
  }
}
```

## 3. 核心实现流程

### 3.1 前端流程

```typescript
// frontend/src/hooks/usePresentationStream.ts
export const usePresentationStream = () => {
  const [slides, setSlides] = useState<Slide[]>([])
  const [progress, setProgress] = useState(0)
  const [connectionState, setConnectionState] = useState<'disconnected' | 'connecting' | 'connected'>('disconnected')
  
  const startGeneration = async (request: GenerationRequest) => {
    // 1. 创建骨架屏
    const skeletonSlides = createSkeletonSlides(request.slideCount)
    setSlides(skeletonSlides)
    
    // 2. 建立SSE连接（支持自动重连）
    const connectSSE = () => {
      setConnectionState('connecting')
      
      const eventSource = new EventSource(`/api/v1/stream/presentations?request_id=${generateRequestId()}`)
      
      eventSource.onopen = () => {
        setConnectionState('connected')
        console.log('SSE连接已建立')
      }
      
      eventSource.onmessage = async (event) => {
        try {
          // 支持gzip压缩的数据解码
          const data = await decodeStreamEvent(event.data)
          
          switch (data.event) {
            case 'slide_content':
              updateSlideContent(data.data)
              break
            case 'image_ready':
              updateSlideImage(data.data)
              break
            case 'progress':
              setProgress(data.data.percent)
              break
            case 'heartbeat':
              // 心跳包，维持连接活性
              break
            case 'complete':
              eventSource.close()
              setConnectionState('disconnected')
              await saveFinalPresentation()
              break
          }
        } catch (error) {
          console.error('处理SSE事件错误:', error)
        }
      }
      
      eventSource.onerror = (error) => {
        console.error('SSE连接错误:', error)
        setConnectionState('disconnected')
        eventSource.close()
        
        // 自动重连机制（指数退避）
        setTimeout(() => {
          if (progress < 100) { // 未完成时重连
            connectSSE()
          }
        }, getRetryDelay())
      }
      
      return eventSource
    }
    
    const eventSource = connectSSE()
    
    // 清理函数
    return () => {
      eventSource.close()
      setConnectionState('disconnected')
    }
  }
}
```

### 3.2 后端流程

```python
# backend/app/api/v1/endpoints/stream.py
@router.get("/presentations")
async def stream_presentation_generation(
    request: Request,
    generation_request: GenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """流式生成演示文稿 - SSE实现"""
    
    async def event_generator():
        stream_service = PresentationStreamService(db)
        
        # 阶段1: 内容生成
        async for event in stream_service.generate_content(generation_request, current_user.id):
            yield f"data: {json.dumps(event)}\n\n"
        
        # 阶段2: 图片生成（批量异步）
        async for event in stream_service.generate_images(generation_request, current_user.id):
            yield f"data: {json.dumps(event)}\n\n"
        
        # 阶段3: 完成处理
        complete_event = await stream_service.complete_generation(generation_request.presentation_id)
        yield f"data: {json.dumps(complete_event)}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
        }
    )
```

### 3.3 批量更新优化

```python
# backend/app/services/stream/presentation_stream_service.py
class PresentationStreamService:
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self._content_chunks = {}  # 分片存储内容
        self._generation_state = {}
        
    async def generate_content(self, request: GenerationRequest, user_id: str):
        """流式生成内容，使用分片内存管理"""
        
        # 初始化生成状态
        request_id = request.get("request_id", generate_request_id())
        self._generation_state[request_id] = {
            "total_slides": request.slide_count,
            "generated_slides": 0,
            "status": "generating"
        }
        
        # 分片生成幻灯片内容
        for slide_index in range(request.slide_count):
            # 生成单张幻灯片内容
            content_chunk = await self._generate_slide_content(slide_index, request)
            
            # 使用分片存储，避免内存大对象
            chunk_key = f"{request_id}_slide_{slide_index}"
            self._content_chunks[chunk_key] = content_chunk
            
            # 更新生成状态
            self._generation_state[request_id]["generated_slides"] += 1
            
            # 流式输出内容事件（支持压缩）
            event_data = {
                "event": "slide_content",
                "data": {
                    "slide_index": slide_index,
                    "content_type": "title",
                    "content": content_chunk["title"],
                    "progress": (slide_index + 1) / request.slide_count * 50,
                    "request_id": request_id
                }
            }
            
            # 压缩事件数据
            compressed_event = await self._compress_event_data(event_data)
            yield compressed_event
            
            # 定期发送心跳包维持连接
            if slide_index % 5 == 0:
                yield await self._create_heartbeat_event(request_id)
        
        # 标记内容生成完成
        self._generation_state[request_id]["status"] = "content_completed"
    
    async def _compress_event_data(self, event_data: Dict) -> str:
        """压缩事件数据"""
        try:
            # 使用gzip压缩大数据事件
            if len(json.dumps(event_data)) > 1024:  # 大于1KB的数据进行压缩
                import gzip
                compressed = gzip.compress(json.dumps(event_data).encode())
                return base64.b64encode(compressed).decode()
            else:
                return json.dumps(event_data)
        except Exception:
            # 压缩失败时回退到原始JSON
            return json.dumps(event_data)
    
    async def _create_heartbeat_event(self, request_id: str) -> str:
        """创建心跳事件"""
        return json.dumps({
            "event": "heartbeat",
            "data": {
                "request_id": request_id,
                "timestamp": datetime.now().isoformat()
            }
        })
    
    async def complete_generation(self, presentation_id: str, request_id: str):
        """单次数据库更新，组装分片内容"""
        # 从分片存储中组装完整内容
        presentation_data = {
            "slides": [],
            "metadata": {},
            "status": "completed"
        }
        
        # 组装所有幻灯片分片
        total_slides = self._generation_state[request_id]["total_slides"]
        for slide_index in range(total_slides):
            chunk_key = f"{request_id}_slide_{slide_index}"
            if chunk_key in self._content_chunks:
                presentation_data["slides"].append(self._content_chunks[chunk_key])
                # 及时释放内存
                del self._content_chunks[chunk_key]
        
        # 单次数据库更新
        if presentation_data["slides"]:
            await self.presentation_service.update_presentation(
                presentation_id,
                {"content": presentation_data}
            )
        
        # 清理生成状态
        if request_id in self._generation_state:
            del self._generation_state[request_id]
        
        return {
            "event": "complete",
            "data": {
                "presentation_id": presentation_id,
                "total_slides": total_slides,
                "generated_slides": len(presentation_data["slides"])
            }
        }
```

## 4. 代码文件组织结构

### 4.1 后端代码结构

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── stream.py          # 流式生成端点（新增）
│   │       │   ├── presentations.py   # 现有演示文稿CRUD
│   │       │   └── generation.py      # 现有生成端点（逐步弃用）
│   │       └── routers.py
│   ├── services/
│   │   ├── stream/                    # 新增流式服务层
│   │   │   ├── presentation_stream_service.py  # 主服务（含分片内存管理）
│   │   │   ├── content_generator.py   # 内容生成器
│   │   │   ├── image_processor.py     # 图片处理器
│   │   │   ├── event_dispatcher.py    # 事件分发器
│   │   │   ├── compression.py         # 数据压缩工具（新增）
│   │   │   └── memory_manager.py      # 内存管理工具（新增）
│   │   ├── ai/                        # 现有AI服务
│   │   │   └── presentation_ai_service.py
│   │   └── generation/                # 现有生成服务
│   │       └── service.py
│   ├── models/
│   │   └── presentation.py            # 增强演示文稿模型
│   └── schemas/
│       └── stream.py                  # 新增流式相关Schema
└── tests/
    └── services/
        └── stream/                    # 流式服务测试
            ├── test_presentation_stream_service.py
            ├── test_event_dispatcher.py
            ├── test_compression.py    # 压缩功能测试（新增）
            └── test_memory_manager.py # 内存管理测试（新增）
```

### 4.2 前端代码结构

```
frontend/
├── src/
│   ├── hooks/
│   │   └── usePresentationStream.ts   # 流式生成自定义Hook（含重连逻辑）
│   ├── components/
│   │   └── presentation/
│   │       ├── PresentationSkeleton.tsx  # 骨架屏组件
│   │       ├── StreamProgress.tsx        # 进度指示器
│   │       ├── SlideStreamRenderer.tsx   # 流式幻灯片渲染器
│   │       └── ConnectionStatus.tsx      # 连接状态指示器（新增）
│   ├── stores/
│   │   └── streamStore.ts              # 流式状态管理
│   └── utils/
│       ├── streamHelpers.ts            # 流式处理工具函数
│       ├── compression.ts              # 数据压缩解压工具（新增）
│       ├── reconnectStrategy.ts        # 重连策略管理（新增）
│       └── eventDecoder.ts             # 事件解码器（新增）
```

## 5. 性能优化策略

### 5.1 数据库写入优化
- **批量更新**: 只在生成完成后进行一次数据库写入
- **内存操作**: 在内存中构建完整演示文稿结构
- **状态跟踪**: 使用内存状态跟踪生成进度，避免频繁DB查询

### 5.2 图片生成优化
- **批量处理**: 所有内容生成完成后，批量进行图片生成
- **异步处理**: 图片生成使用异步任务，不阻塞主流程
- **缓存利用**: 充分利用COS智能检索，避免重复生成

### 5.3 网络传输优化
- **SSE协议**: 使用Server-Sent Events替代轮询
- **事件压缩**: 对传输数据进行压缩优化，使用gzip压缩事件数据
- **连接复用**: 保持长连接，减少连接建立开销
- **二进制协议**: 对于大量数据传输，考虑使用Protobuf或MessagePack替代JSON

### 5.4 内存管理优化
- **分片存储**: 将大型演示文稿内容分片存储在内存中，避免单一大对象
- **滑动窗口**: 使用滑动窗口机制管理内存中的内容片段
- **增量构建**: 逐步构建演示文稿结构，而非一次性加载全部内容
- **内存回收**: 实现智能的内存回收策略，及时释放不再需要的数据

### 5.5 SSE连接可靠性
- **自动重连**: 实现前端SSE连接的自动重连机制
- **断点续传**: 支持生成进度的断点续传功能
- **心跳检测**: 定期发送心跳包维持连接活性
- **超时处理**: 合理的连接超时和重试策略

## 6. 迁移计划

### 6.1 阶段一：基础架构搭建（1-2周）
- [ ] 创建流式服务层基础结构
- [ ] 实现SSE端点框架
- [ ] 设计并实现事件数据格式

### 6.2 阶段二：内容流式生成（2-3周）
- [ ] 实现内容流式生成服务
- [ ] 前端骨架屏和内容更新逻辑
- [ ] 基础进度跟踪功能

### 6.3 阶段三：图片批量处理（2周）
- [ ] 实现批量图片生成和处理
- [ ] 图片加载状态管理
- [ ] COS存储集成优化

### 6.4 阶段四：性能优化和测试（1-2周）
- [ ] 数据库写入优化
- [ ] 网络传输优化
- [ ] 完整测试和性能基准

## 7. 风险评估

### 7.1 技术风险
- **SSE连接稳定性**: 需要处理连接中断和重连
- **内存使用**: 大量演示文稿内容的内存管理
- **并发处理**: 多个用户同时生成的资源竞争

### 7.2 迁移风险
- **现有功能兼容**: 确保现有生成功能不受影响
- **数据一致性**: 流式过程中的数据一致性保证
- **回滚方案**: 准备完善的回滚机制

## 8. 监控和日志

- **实时监控**: 流式连接数、生成进度、错误率
- **详细日志**: 每个生成阶段的操作日志
- **性能指标**: 生成时长、资源使用、网络延迟

这个重构方案提供了完整的架构设计，既满足了用户体验需求，又保证了系统性能和可维护性。方案采用渐进式实现，风险可控，迁移路径清晰。