# Presenton架构设计图

## 1. 系统整体架构图

### 1.1 高层架构视图

```mermaid
graph TB
    subgraph "用户层"
        U1[Web浏览器]
        U2[移动设备]
    end
    
    subgraph "前端层"
        F1[Next.js应用]
        F2[React组件]
        F3[Redux状态管理]
        F4[UI组件库]
    end
    
    subgraph "API网关层"
        A1[FastAPI路由]
        A2[中间件]
        A3[认证授权]
        A4[请求验证]
    end
    
    subgraph "业务逻辑层"
        B1[演示文稿生成]
        B2[内容编辑]
        B3[文件处理]
        B4[主题管理]
    end
    
    subgraph "AI处理层"
        AI1[LLM集成]
        AI2[文档解析]
        AI3[内容生成]
        AI4[图片生成]
    end
    
    subgraph "数据层"
        D1[SQLite数据库]
        D2[文件存储]
        D3[ChromaDB向量库]
        D4[Redis缓存]
    end
    
    U1 --> F1
    U2 --> F1
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F1 --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    A4 --> B2
    A4 --> B3
    A4 --> B4
    B1 --> AI1
    B2 --> AI2
    B3 --> AI3
    B4 --> AI4
    B1 --> D1
    B2 --> D2
    B3 --> D3
    B4 --> D4
```

### 1.2 技术栈架构图

```mermaid
graph LR
    subgraph "前端技术栈"
        FE1[Next.js 14]
        FE2[React 18]
        FE3[TypeScript]
        FE4[Tailwind CSS]
        FE5[Redux Toolkit]
        FE6[Radix UI]
    end
    
    subgraph "后端技术栈"
        BE1[FastAPI]
        BE2[Python 3.10+]
        BE3[SQLModel]
        BE4[Pydantic]
        BE5[Uvicorn]
        BE6[LangChain]
    end
    
    subgraph "AI技术栈"
        AI1[OpenAI GPT]
        AI2[Google Gemini]
        AI3[ChromaDB]
        AI4[向量搜索]
        AI5[文档处理]
        AI6[图片生成]
    end
    
    subgraph "存储技术栈"
        ST1[SQLite]
        ST2[文件系统]
        ST3[Redis]
        ST4[向量数据库]
    end
    
    FE1 --> FE2
    FE2 --> FE3
    FE3 --> FE4
    FE4 --> FE5
    FE5 --> FE6
    
    BE1 --> BE2
    BE2 --> BE3
    BE3 --> BE4
    BE4 --> BE5
    BE5 --> BE6
    
    AI1 --> AI2
    AI2 --> AI3
    AI3 --> AI4
    AI4 --> AI5
    AI5 --> AI6
    
    ST1 --> ST2
    ST2 --> ST3
    ST3 --> ST4
```

## 2. 前端架构设计图

### 2.1 前端组件架构

```mermaid
graph TD
    subgraph "页面层"
        P1[首页]
        P2[仪表板]
        P3[上传页面]
        P4[创建页面]
        P5[编辑页面]
        P6[主题页面]
    end
    
    subgraph "布局层"
        L1[根布局]
        L2[导航组件]
        L3[侧边栏]
        L4[页脚]
    end
    
    subgraph "业务组件层"
        C1[演示编辑器]
        C2[幻灯片组件]
        C3[图表编辑器]
        C4[图片编辑器]
        C5[文本编辑器]
        C6[主题设置]
    end
    
    subgraph "UI组件层"
        U1[按钮]
        U2[输入框]
        U3[对话框]
        U4[下拉菜单]
        U5[进度条]
        U6[工具提示]
    end
    
    subgraph "状态管理层"
        S1[Redux Store]
        S2[演示状态]
        S3[主题状态]
        S4[上传状态]
    end
    
    subgraph "服务层"
        API1[API服务]
        API2[文件服务]
        API3[主题服务]
        API4[工具函数]
    end
    
    P1 --> L1
    P2 --> L1
    P3 --> L1
    P4 --> L1
    P5 --> L1
    P6 --> L1
    
    L1 --> L2
    L1 --> L3
    L1 --> L4
    
    P5 --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
    C1 --> C5
    P6 --> C6
    
    C1 --> U1
    C2 --> U2
    C3 --> U3
    C4 --> U4
    C5 --> U5
    C6 --> U6
    
    C1 --> S1
    S1 --> S2
    S1 --> S3
    S1 --> S4
    
    C1 --> API1
    C2 --> API2
    C6 --> API3
    API1 --> API4
```

### 2.2 前端数据流架构

```mermaid
graph LR
    subgraph "用户交互"
        UI1[用户操作]
        UI2[事件触发]
    end
    
    subgraph "组件层"
        CP1[React组件]
        CP2[事件处理]
        CP3[状态更新]
    end
    
    subgraph "状态管理"
        ST1[Redux Action]
        ST2[Reducer处理]
        ST3[State更新]
    end
    
    subgraph "副作用处理"
        SE1[API调用]
        SE2[异步操作]
        SE3[缓存处理]
    end
    
    subgraph "数据持久化"
        DP1[本地存储]
        DP2[服务器同步]
        DP3[状态恢复]
    end
    
    UI1 --> UI2
    UI2 --> CP1
    CP1 --> CP2
    CP2 --> CP3
    CP3 --> ST1
    ST1 --> ST2
    ST2 --> ST3
    ST3 --> SE1
    SE1 --> SE2
    SE2 --> SE3
    SE3 --> DP1
    DP1 --> DP2
    DP2 --> DP3
    DP3 --> CP1
```

## 3. 后端架构设计图

### 3.1 后端服务架构

```mermaid
graph TB
    subgraph "API层"
        API1[FastAPI应用]
        API2[路由处理]
        API3[中间件]
        API4[异常处理]
    end
    
    subgraph "业务逻辑层"
        BL1[演示文稿服务]
        BL2[文件处理服务]
        BL3[AI集成服务]
        BL4[主题管理服务]
    end
    
    subgraph "数据访问层"
        DA1[数据库操作]
        DA2[文件操作]
        DA3[缓存操作]
        DA4[外部API调用]
    end
    
    subgraph "核心模块"
        CM1[PPT生成器]
        CM2[文档处理器]
        CM3[图片处理器]
        CM4[图表生成器]
    end
    
    subgraph "工具模块"
        TM1[日志服务]
        TM2[配置管理]
        TM3[验证工具]
        TM4[工具函数]
    end
    
    API1 --> API2
    API2 --> API3
    API3 --> API4
    
    API2 --> BL1
    API2 --> BL2
    API2 --> BL3
    API2 --> BL4
    
    BL1 --> DA1
    BL2 --> DA2
    BL3 --> DA3
    BL4 --> DA4
    
    BL1 --> CM1
    BL2 --> CM2
    BL3 --> CM3
    BL4 --> CM4
    
    API3 --> TM1
    BL1 --> TM2
    DA1 --> TM3
    CM1 --> TM4
```

### 3.2 请求处理流程

```mermaid
sequenceDiagram
    participant C as 客户端
    participant R as 路由层
    participant M as 中间件
    participant H as 处理器
    participant S as 服务层
    participant D as 数据层
    
    C->>R: HTTP请求
    R->>M: 请求验证
    M->>M: 认证授权
    M->>M: 数据验证
    M->>H: 转发请求
    H->>S: 调用业务逻辑
    S->>D: 数据库操作
    D-->>S: 返回数据
    S-->>H: 处理结果
    H-->>M: 响应数据
    M-->>R: 中间件处理
    R-->>C: HTTP响应
```

## 4. AI处理架构图

### 4.1 AI服务集成架构

```mermaid
graph TB
    subgraph "AI服务接口层"
        AI1[LLM配置管理]
        AI2[提供商适配器]
        AI3[请求路由]
        AI4[响应处理]
    end
    
    subgraph "LLM提供商"
        LLM1[OpenAI GPT]
        LLM2[Google Gemini]
        LLM3[Anthropic Claude]
        LLM4[本地模型]
    end
    
    subgraph "处理流水线"
        PL1[文档解析]
        PL2[内容提取]
        PL3[语义分析]
        PL4[内容生成]
    end
    
    subgraph "专用处理器"
        SP1[文本生成器]
        SP2[图片生成器]
        SP3[图表生成器]
        SP4[摘要生成器]
    end
    
    subgraph "向量处理"
        VP1[文本向量化]
        VP2[图片向量化]
        VP3[相似度计算]
        VP4[检索增强]
    end
    
    AI1 --> AI2
    AI2 --> AI3
    AI3 --> AI4
    
    AI2 --> LLM1
    AI2 --> LLM2
    AI2 --> LLM3
    AI2 --> LLM4
    
    AI4 --> PL1
    PL1 --> PL2
    PL2 --> PL3
    PL3 --> PL4
    
    PL4 --> SP1
    PL4 --> SP2
    PL4 --> SP3
    PL4 --> SP4
    
    PL2 --> VP1
    PL2 --> VP2
    VP1 --> VP3
    VP2 --> VP3
    VP3 --> VP4
    VP4 --> PL4
```

### 4.2 PPT生成流程

```mermaid
graph TD
    subgraph "输入处理"
        I1[用户提示词]
        I2[上传文档]
        I3[参考图片]
        I4[配置参数]
    end
    
    subgraph "内容分析"
        A1[文档解析]
        A2[内容提取]
        A3[主题识别]
        A4[结构分析]
    end
    
    subgraph "大纲生成"
        O1[标题生成]
        O2[章节规划]
        O3[内容分配]
        O4[类型选择]
    end
    
    subgraph "内容生成"
        G1[文本生成]
        G2[图表生成]
        G3[图片生成]
        G4[图标选择]
    end
    
    subgraph "样式应用"
        S1[主题应用]
        S2[布局调整]
        S3[颜色配置]
        S4[字体设置]
    end
    
    subgraph "文件输出"
        F1[PPTX创建]
        F2[文件保存]
        F3[预览生成]
        F4[下载准备]
    end
    
    I1 --> A1
    I2 --> A1
    I3 --> A2
    I4 --> A3
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    
    A4 --> O1
    O1 --> O2
    O2 --> O3
    O3 --> O4
    
    O4 --> G1
    O4 --> G2
    O4 --> G3
    O4 --> G4
    
    G1 --> S1
    G2 --> S2
    G3 --> S3
    G4 --> S4
    
    S1 --> F1
    S2 --> F1
    S3 --> F2
    S4 --> F2
    
    F1 --> F2
    F2 --> F3
    F3 --> F4
```

## 5. 数据库架构图

### 5.1 数据库设计架构

```mermaid
erDiagram
    PresentationSqlModel ||--o{ SlideSqlModel : "一对多"
    PresentationSqlModel {
        string id PK "演示文稿ID"
        datetime created_at "创建时间"
        string prompt "用户提示词"
        int n_slides "幻灯片数量"
        json theme "主题配置"
        string title "标题"
        string summary "摘要"
        string thumbnail "缩略图"
    }
    
    SlideSqlModel {
        string id PK "幻灯片ID"
        int index "索引序号"
        int type "幻灯片类型"
        string presentation FK "演示文稿ID"
        json content "内容数据"
        json images "图片列表"
        json icons "图标列表"
        json properties "属性配置"
    }
    
    KeyValueSqlModel {
        string id PK "键值ID"
        string key "键名"
        json value "值"
    }
    
    PreferencesSqlModel {
        int id PK "偏好ID"
        json theme "用户主题"
    }
```

### 5.2 存储架构设计

```mermaid
graph TB
    subgraph "应用数据库"
        DB1[SQLite主库]
        DB2[演示文稿表]
        DB3[幻灯片表]
        DB4[配置表]
    end
    
    subgraph "向量数据库"
        VDB1[ChromaDB]
        VDB2[图标向量]
        VDB3[图片向量]
        VDB4[文本向量]
    end
    
    subgraph "文件存储"
        FS1[本地文件系统]
        FS2[上传文件]
        FS3[生成文件]
        FS4[临时文件]
    end
    
    subgraph "缓存系统"
        CS1[内存缓存]
        CS2[Redis缓存]
        CS3[会话缓存]
        CS4[文件缓存]
    end
    
    subgraph "备份系统"
        BS1[数据库备份]
        BS2[文件备份]
        BS3[增量备份]
        BS4[恢复机制]
    end
    
    DB1 --> DB2
    DB1 --> DB3
    DB1 --> DB4
    
    VDB1 --> VDB2
    VDB1 --> VDB3
    VDB1 --> VDB4
    
    FS1 --> FS2
    FS1 --> FS3
    FS1 --> FS4
    
    CS1 --> CS2
    CS2 --> CS3
    CS3 --> CS4
    
    DB1 --> BS1
    FS1 --> BS2
    BS1 --> BS3
    BS2 --> BS3
    BS3 --> BS4
```

## 6. 部署架构图

### 6.1 开发环境架构

```mermaid
graph TB
    subgraph "开发环境"
        DEV1[开发者机器]
        DEV2[VS Code]
        DEV3[Git版本控制]
        DEV4[本地调试]
    end
    
    subgraph "前端开发"
        FD1[Next.js Dev Server]
        FD2[热重载]
        FD3[TypeScript检查]
        FD4[ESLint检查]
    end
    
    subgraph "后端开发"
        BD1[FastAPI Dev Server]
        BD2[自动重载]
        BD3[API文档]
        BD4[测试环境]
    end
    
    subgraph "数据库"
        DB1[SQLite本地库]
        DB2[测试数据]
        DB3[开发数据]
    end
    
    DEV1 --> DEV2
    DEV2 --> DEV3
    DEV3 --> DEV4
    
    DEV4 --> FD1
    FD1 --> FD2
    FD2 --> FD3
    FD3 --> FD4
    
    DEV4 --> BD1
    BD1 --> BD2
    BD2 --> BD3
    BD3 --> BD4
    
    BD1 --> DB1
    DB1 --> DB2
    DB2 --> DB3
```

### 6.2 生产环境架构

```mermaid
graph TB
    subgraph "负载均衡层"
        LB1[Nginx]
        LB2[SSL终端]
        LB3[反向代理]
        LB4[静态文件服务]
    end
    
    subgraph "应用服务层"
        AS1[Next.js应用]
        AS2[FastAPI服务]
        AS3[进程管理]
        AS4[健康检查]
    end
    
    subgraph "数据服务层"
        DS1[PostgreSQL]
        DS2[Redis集群]
        DS3[文件存储]
        DS4[备份服务]
    end
    
    subgraph "监控服务层"
        MS1[日志收集]
        MS2[性能监控]
        MS3[错误追踪]
        MS4[告警系统]
    end
    
    subgraph "外部服务"
        ES1[CDN服务]
        ES2[AI服务]
        ES3[邮件服务]
        ES4[存储服务]
    end
    
    LB1 --> LB2
    LB2 --> LB3
    LB3 --> LB4
    
    LB3 --> AS1
    LB3 --> AS2
    AS1 --> AS3
    AS2 --> AS3
    AS3 --> AS4
    
    AS2 --> DS1
    AS2 --> DS2
    AS2 --> DS3
    DS1 --> DS4
    
    AS1 --> MS1
    AS2 --> MS1
    MS1 --> MS2
    MS2 --> MS3
    MS3 --> MS4
    
    LB4 --> ES1
    AS2 --> ES2
    MS4 --> ES3
    DS3 --> ES4
```

## 7. 安全架构图

### 7.1 安全防护架构

```mermaid
graph TB
    subgraph "网络安全层"
        NS1[防火墙]
        NS2[DDoS防护]
        NS3[WAF防护]
        NS4[SSL/TLS]
    end
    
    subgraph "应用安全层"
        AS1[身份认证]
        AS2[权限控制]
        AS3[会话管理]
        AS4[输入验证]
    end
    
    subgraph "数据安全层"
        DS1[数据加密]
        DS2[访问控制]
        DS3[审计日志]
        DS4[备份加密]
    end
    
    subgraph "API安全层"
        API1[API网关]
        API2[限流控制]
        API3[签名验证]
        API4[CORS配置]
    end
    
    subgraph "文件安全层"
        FS1[文件类型检查]
        FS2[病毒扫描]
        FS3[大小限制]
        FS4[路径验证]
    end
    
    NS1 --> NS2
    NS2 --> NS3
    NS3 --> NS4
    
    NS4 --> AS1
    AS1 --> AS2
    AS2 --> AS3
    AS3 --> AS4
    
    AS4 --> DS1
    DS1 --> DS2
    DS2 --> DS3
    DS3 --> DS4
    
    AS2 --> API1
    API1 --> API2
    API2 --> API3
    API3 --> API4
    
    AS4 --> FS1
    FS1 --> FS2
    FS2 --> FS3
    FS3 --> FS4
```

### 7.2 数据流安全架构

```mermaid
graph LR
    subgraph "客户端"
        C1[用户浏览器]
        C2[HTTPS加密]
        C3[客户端验证]
    end
    
    subgraph "传输层"
        T1[TLS加密]
        T2[证书验证]
        T3[完整性检查]
    end
    
    subgraph "网关层"
        G1[API网关]
        G2[认证验证]
        G3[授权检查]
    end
    
    subgraph "应用层"
        A1[输入验证]
        A2[业务逻辑]
        A3[输出过滤]
    end
    
    subgraph "数据层"
        D1[加密存储]
        D2[访问日志]
        D3[备份保护]
    end
    
    C1 --> C2
    C2 --> C3
    C3 --> T1
    T1 --> T2
    T2 --> T3
    T3 --> G1
    G1 --> G2
    G2 --> G3
    G3 --> A1
    A1 --> A2
    A2 --> A3
    A3 --> D1
    D1 --> D2
    D2 --> D3
```

这些架构设计图全面展示了Presenton系统的各个层面，为B/S架构的AI PPT生成系统提供了清晰的技术指导和实现蓝图。 