# Presenton核心数据结构与数据库设计

## 1. 数据库设计概览

Presenton系统采用SQLite作为主数据库，使用SQLModel作为ORM框架，提供类型安全的数据库操作。系统还集成了ChromaDB向量数据库用于图标和图片的语义搜索。

### 1.1 数据库架构图

```mermaid
erDiagram
    PresentationSqlModel ||--o{ SlideSqlModel : contains
    PresentationSqlModel {
        string id PK
        datetime created_at
        string prompt
        int n_slides
        json theme
        string file
        string title
        json titles
        string language
        string summary
        string thumbnail
        json data
    }
    
    SlideSqlModel {
        string id PK
        int index
        int type
        int design_index
        json images
        json icons
        string presentation FK
        json content
        json properties
    }
    
    KeyValueSqlModel {
        string id PK
        string key
        json value
    }
    
    PreferencesSqlModel {
        int id PK
        json theme
    }
```

### 1.2 数据存储策略

- **关系数据**: 使用SQLite存储结构化数据
- **文件存储**: 使用文件系统存储上传的文档、图片和生成的PPTX文件
- **向量存储**: 使用ChromaDB存储图标和图片的向量表示
- **缓存数据**: 使用内存缓存临时数据和会话信息

## 2. 数据库模型详解

### 2.1 演示文稿模型 (PresentationSqlModel)

**用途**: 存储演示文稿的基本信息和配置

```python
class PresentationSqlModel(SQLModel, table=True):
    id: str = Field(default_factory=get_random_uuid, primary_key=True)
    created_at: datetime = Field(default=datetime.now())
    prompt: Optional[str] = None              # 用户输入的提示词
    n_slides: int                             # 幻灯片总数
    theme: Optional[dict] = Field(default=None) # 主题配置信息
    file: Optional[str] = None                # 关联的文件路径
    title: Optional[str] = None               # 演示文稿标题
    titles: Optional[List[str]] = Field(default=None) # 候选标题列表
    language: Optional[str] = None            # 语言设置
    summary: Optional[str] = None             # 演示文稿摘要
    thumbnail: Optional[str] = None           # 缩略图路径
    data: Optional[dict] = Field(default=None) # 扩展数据字段
```

**字段说明**:
- `id`: UUID主键，唯一标识演示文稿
- `created_at`: 创建时间戳
- `prompt`: 用户输入的生成提示词
- `n_slides`: 幻灯片数量
- `theme`: JSON格式的主题配置（颜色、字体等）
- `file`: 关联的源文件路径
- `title`: 最终确定的标题
- `titles`: AI生成的候选标题列表
- `language`: 演示文稿语言（如：zh-CN, en-US）
- `summary`: AI生成的内容摘要
- `thumbnail`: 演示文稿缩略图路径
- `data`: 扩展数据，用于存储额外的元数据

### 2.2 幻灯片模型 (SlideSqlModel)

**用途**: 存储单个幻灯片的内容和配置信息

```python
class SlideSqlModel(SQLModel, table=True):
    id: str = Field(default_factory=get_random_uuid, primary_key=True)
    index: int = Field(index=True)            # 幻灯片在演示中的索引
    type: int                                 # 幻灯片类型 (1-9)
    design_index: Optional[int] = None        # 设计模板索引
    images: Optional[List[str]] = Field(default=None) # 关联的图片路径列表
    icons: Optional[List[str]] = Field(default=None)  # 关联的图标路径列表
    presentation: str                         # 所属演示文稿ID (外键)
    content: dict = Field(default=None)       # 幻灯片内容数据
    properties: Optional[dict] = Field(default=None) # 布局和样式属性
```

**字段说明**:
- `id`: UUID主键
- `index`: 幻灯片在演示文稿中的顺序索引
- `type`: 幻灯片类型（1-9种预定义布局）
- `design_index`: 设计变体索引
- `images`: JSON数组，存储图片文件路径
- `icons`: JSON数组，存储图标文件路径
- `presentation`: 关联的演示文稿ID
- `content`: JSON格式的幻灯片内容
- `properties`: JSON格式的布局属性

### 2.3 键值存储模型 (KeyValueSqlModel)

**用途**: 存储系统配置和临时数据

```python
class KeyValueSqlModel(SQLModel, table=True):
    id: str = Field(default_factory=get_random_uuid, primary_key=True)
    key: str = Field(index=True)              # 键名
    value: dict = Field(default=None)         # 值（JSON格式）
```

### 2.4 用户偏好模型 (PreferencesSqlModel)

**用途**: 存储用户的个人偏好设置

```python
class PreferencesSqlModel(SQLModel, table=True):
    id: int = Field(default=0, primary_key=True)
    theme: Optional[dict] = Field(default=None) # 用户自定义主题
```

## 3. 业务数据模型

### 3.1 幻灯片类型系统

系统定义了9种不同的幻灯片类型，每种类型有特定的内容结构：

```python
class SlideType(Enum):
    type1 = 1  # 标题 + 描述 + 图片
    type2 = 2  # 标题 + 项目列表
    type3 = 3  # 标题 + 项目列表 + 图片
    type4 = 4  # 标题 + 项目列表 + 多图片
    type5 = 5  # 标题 + 描述 + 图表
    type6 = 6  # 标题 + 描述 + 项目列表
    type7 = 7  # 标题 + 项目列表 + 图标
    type8 = 8  # 标题 + 描述 + 项目列表 + 图标
    type9 = 9  # 标题 + 项目列表 + 图表
```

### 3.2 内容类型模型

#### 3.2.1 基础内容模型

```python
class SlideContentModel(BaseModel):
    title: str  # 幻灯片标题

class HeadingModel(BaseModel):
    heading: str      # 项目标题
    description: str  # 项目描述
```

#### 3.2.2 具体内容类型

**Type1 - 标题+描述+图片**
```python
class Type1Content(SlideContentModel):
    body: str                    # 主要描述文本
    image_prompts: List[str]     # 图片生成提示词列表
```

**Type2 - 标题+项目列表**
```python
class Type2Content(SlideContentModel):
    body: List[HeadingModel]     # 项目列表
```

**Type3 - 标题+项目列表+图片**
```python
class Type3Content(SlideContentModel):
    body: List[HeadingModel]     # 项目列表
    image_prompts: List[str]     # 图片生成提示词列表
```

**Type4 - 标题+项目列表+多图片**
```python
class Type4Content(SlideContentModel):
    body: List[HeadingModel]     # 项目列表
    image_prompts: List[str]     # 多个图片生成提示词
```

**Type5 - 标题+描述+图表**
```python
class Type5Content(SlideContentModel):
    body: str                    # 描述文本
    graph: GraphModel            # 图表数据模型
```

**Type6 - 标题+描述+项目列表**
```python
class Type6Content(SlideContentModel):
    description: str             # 主要描述
    body: List[HeadingModel]     # 项目列表
```

**Type7 - 标题+项目列表+图标**
```python
class Type7Content(SlideContentModel):
    body: List[HeadingModel]                      # 项目列表
    icon_queries: List[IconQueryCollectionModel]  # 图标查询列表
```

**Type8 - 标题+描述+项目列表+图标**
```python
class Type8Content(SlideContentModel):
    description: str                              # 主要描述
    body: List[HeadingModel]                      # 项目列表
    icon_queries: List[IconQueryCollectionModel]  # 图标查询列表
```

**Type9 - 标题+项目列表+图表**
```python
class Type9Content(SlideContentModel):
    body: List[HeadingModel]     # 项目列表
    graph: GraphModel            # 图表数据模型
```

### 3.3 图表数据模型

#### 3.3.1 图表类型枚举

```python
class GraphTypeEnum(Enum):
    pie = "pie"          # 饼图
    bar = "bar"          # 柱状图
    scatter = "scatter"  # 散点图
    bubble = "bubble"    # 气泡图
    line = "line"        # 折线图
    table = "table"      # 表格
```

#### 3.3.2 图表数据结构

**基础图表模型**
```python
class GraphModel(BaseModel):
    id: Optional[str] = None
    style: Optional[dict] = {}
    name: str                    # 图表名称
    type: GraphTypeEnum          # 图表类型
    presentation: Optional[str] = None
    unit: Optional[str] = None   # 数据单位
    data: Union[
        PieChartDataModel,
        LineChartDataModel,
        BubbleChartDataModel,
        BarGraphDataModel,
        TableDataModel
    ]
```

**柱状图数据模型**
```python
class BarGraphDataModel(BaseModel):
    categories: List[str]        # X轴类别
    series: List[BarSeriesModel] # 数据系列（最多3个）

class BarSeriesModel(BaseModel):
    name: str                    # 系列名称
    data: List[float]            # 数值数据
```

**折线图数据模型**
```python
class LineChartDataModel(BaseModel):
    categories: List[str]         # X轴类别
    series: List[LineSeriesModel] # 数据系列（最多3个）

class LineSeriesModel(BaseModel):
    name: str                     # 系列名称
    data: List[float]             # 数值数据
```

**饼图数据模型**
```python
class PieChartDataModel(BaseModel):
    categories: List[str]              # 分类标签
    series: List[PieChartSeriesModel]  # 数据系列（只能有1个）

class PieChartSeriesModel(BaseModel):
    data: List[float]                  # 数值数据
```

**散点图数据模型**
```python
class ScatterChartDataModel(BaseModel):
    series: List[ScatterSeriesModel]

class ScatterSeriesModel(BaseModel):
    name: str                    # 系列名称
    points: List[PointModel]     # 坐标点列表

class PointModel(BaseModel):
    x: float
    y: float
```

**气泡图数据模型**
```python
class BubbleChartDataModel(BaseModel):
    series: List[BubbleSeriesModel]

class BubbleSeriesModel(BaseModel):
    name: str                        # 系列名称
    points: List[PointWithRadius]    # 带半径的坐标点

class PointWithRadius(PointModel):
    radius: Optional[float] = None   # 气泡半径
```

## 4. 前端数据模型

### 4.1 TypeScript类型定义

#### 4.1.1 演示文稿相关类型

```typescript
interface Presentation {
  id: string;
  title: string;
  created_at: string;
  n_slides: number;
  theme: Theme;
  summary: string;
  thumbnail: string;
  prompt?: string;
  language?: string;
}

interface Slide {
  id: string;
  index: number;
  type: SlideType;
  design_index?: number;
  content: SlideContent;
  images: string[];
  icons: string[];
  properties?: SlideProperties;
}

enum SlideType {
  TYPE1 = 1,
  TYPE2 = 2,
  TYPE3 = 3,
  TYPE4 = 4,
  TYPE5 = 5,
  TYPE6 = 6,
  TYPE7 = 7,
  TYPE8 = 8,
  TYPE9 = 9
}
```

#### 4.1.2 主题配置类型

```typescript
interface Theme {
  primary_color: string;      // 主色调 #5146E5
  secondary_color: string;    // 次要颜色 #F8F9FA
  accent_color: string;       // 强调色 #FF6B6B
  background_color: string;   // 背景色 #FFFFFF
  text_color: string;         // 文本颜色 #333333
  font_family: string;        // 字体族 Inter
  font_size: number;          // 字体大小 16
}

interface CustomColors {
  primary: string;
  secondary: string;
  accent: string;
  background: string;
  text: string;
}
```

#### 4.1.3 内容类型定义

```typescript
interface SlideContent {
  title: string;
  body?: string | HeadingItem[];
  description?: string;
  image_prompts?: string[];
  icon_queries?: IconQuery[];
  graph?: ChartData;
}

interface HeadingItem {
  heading: string;
  description: string;
}

interface IconQuery {
  queries: string[];
}
```

#### 4.1.4 图表数据类型

```typescript
interface ChartData {
  id?: string;
  name: string;
  type: ChartType;
  unit?: string;
  data: ChartDataset;
  style?: ChartStyle;
}

enum ChartType {
  BAR = 'bar',
  LINE = 'line',
  PIE = 'pie',
  SCATTER = 'scatter',
  BUBBLE = 'bubble',
  TABLE = 'table'
}

interface ChartDataset {
  categories: string[];
  series: ChartSeries[];
}

interface ChartSeries {
  name: string;
  data: number[] | Point[] | PointWithRadius[];
}

interface Point {
  x: number;
  y: number;
}

interface PointWithRadius extends Point {
  radius?: number;
}
```

### 4.2 Redux状态结构

#### 4.2.1 全局状态类型

```typescript
interface RootState {
  presentationGeneration: PresentationGenerationState;
  presentationUpload: PresentationUploadState;
  theme: ThemeState;
}

interface PresentationGenerationState {
  currentPresentation: Presentation | null;
  slides: Slide[];
  currentSlide: number;
  isGenerating: boolean;
  generationProgress: number;
  generationSession: string | null;
  error: string | null;
}

interface PresentationUploadState {
  documents: UploadedFile[];
  images: UploadedFile[];
  uploadProgress: number;
  isUploading: boolean;
  error: string | null;
}

interface ThemeState {
  currentTheme: Theme;
  customColors: CustomColors;
  availableThemes: Theme[];
}
```

#### 4.2.2 文件上传类型

```typescript
interface UploadedFile {
  id: string;
  name: string;
  path: string;
  size: number;
  type: string;
  uploadedAt: string;
}

interface FileUploadResponse {
  documents: string[];
  images: string[];
}
```

## 5. API数据模型

### 5.1 请求模型

#### 5.1.1 演示文稿创建请求

```python
class GeneratePresentationRequirementsRequest(BaseModel):
    prompt: str                          # 生成提示词
    n_slides: int                        # 幻灯片数量
    language: Optional[str] = "zh-CN"    # 语言设置
    documents: Optional[List[str]] = []   # 文档路径列表
    images: Optional[List[str]] = []      # 图片路径列表
```

#### 5.1.2 演示文稿生成请求

```python
class PresentationGenerateRequest(BaseModel):
    presentation_id: str                 # 演示文稿ID
    theme: Optional[dict] = None         # 主题配置
    images: Optional[List[str]] = []     # 图片列表
    watermark: bool = True               # 是否添加水印
    titles: Optional[List[str]] = []     # 标题选项
```

#### 5.1.3 幻灯片编辑请求

```python
class EditPresentationSlideRequest(BaseModel):
    presentation_id: str                 # 演示文稿ID
    index: int                          # 幻灯片索引
    prompt: str                         # 编辑指令
```

#### 5.1.4 主题更新请求

```python
class UpdatePresentationThemeRequest(BaseModel):
    presentation_id: str                 # 演示文稿ID
    theme: dict                         # 新主题配置
```

### 5.2 响应模型

#### 5.2.1 演示文稿和幻灯片响应

```python
class PresentationAndSlides(BaseModel):
    presentation: PresentationSqlModel   # 演示文稿信息
    slides: List[SlideModel]            # 幻灯片列表

class PresentationAndPath(BaseModel):
    presentation_id: str                # 演示文稿ID
    path: str                          # 文件路径

class PresentationAndUrl(BaseModel):
    presentation_id: str                # 演示文稿ID
    url: str                           # 访问URL
```

#### 5.2.2 文件相关响应

```python
class DocumentsAndImagesPath(BaseModel):
    documents: List[str]                # 文档路径列表
    images: List[str]                   # 图片路径列表

class PresentationAndPaths(BaseModel):
    presentation_id: str                # 演示文稿ID
    paths: List[str]                    # 文件路径列表

class PresentationAndUrls(BaseModel):
    presentation_id: str                # 演示文稿ID
    urls: List[str]                     # URL列表
```

## 6. 数据关系和约束

### 6.1 主要关系

1. **一对多关系**:
   - 一个演示文稿包含多个幻灯片
   - 一个幻灯片可以包含多个图片/图标

2. **外键约束**:
   - `SlideSqlModel.presentation` → `PresentationSqlModel.id`

3. **索引优化**:
   - `SlideSqlModel.index`: 用于快速排序和查找
   - `KeyValueSqlModel.key`: 用于快速键值查找

### 6.2 数据完整性

1. **必填字段验证**:
   - 演示文稿必须有标题和幻灯片数量
   - 幻灯片必须有类型和内容

2. **数据类型约束**:
   - 幻灯片类型限制在1-9范围内
   - JSON字段使用Pydantic模型验证

3. **业务逻辑约束**:
   - 幻灯片索引必须连续且唯一
   - 图表数据系列数量有限制（最多3个）

## 7. 数据迁移和版本控制

### 7.1 数据库迁移策略

```python
# 数据库初始化
SQLModel.metadata.create_all(sql_engine)

# 版本控制
class DatabaseVersion(SQLModel, table=True):
    version: str = Field(primary_key=True)
    applied_at: datetime = Field(default=datetime.now())
```

### 7.2 数据备份和恢复

- **自动备份**: 定期备份SQLite数据库文件
- **文件备份**: 同步备份上传的文档和生成的文件
- **增量备份**: 基于时间戳的增量数据备份

## 8. 性能优化

### 8.1 数据库优化

- **索引策略**: 为常用查询字段创建索引
- **查询优化**: 使用SQLModel的查询优化功能
- **连接池**: 配置合适的数据库连接池

### 8.2 数据缓存

- **内存缓存**: 缓存常用的演示文稿和主题数据
- **Redis缓存**: 缓存生成会话和临时数据
- **文件缓存**: 缓存生成的图片和图标

## 9. 安全考虑

### 9.1 数据安全

- **敏感数据加密**: 对用户提示词等敏感信息加密存储
- **访问控制**: 基于用户ID的数据访问控制
- **SQL注入防护**: 使用ORM防止SQL注入攻击

### 9.2 文件安全

- **文件类型验证**: 严格验证上传文件类型
- **文件大小限制**: 限制单个文件和总文件大小
- **路径安全**: 防止路径遍历攻击

这个数据结构设计为Presenton系统提供了完整的数据管理能力，支持复杂的演示文稿生成和编辑功能，同时保证了数据的完整性和安全性。 