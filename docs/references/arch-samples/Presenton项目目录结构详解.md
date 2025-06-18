# Presenton项目目录结构详解

## 1. 项目根目录结构

```
presenton/
├── .git/                          # Git版本控制
├── .gitignore                     # Git忽略文件配置
├── .vscode/                       # VS Code配置
│   └── tasks.json                 # 任务配置
├── LICENSE                        # 开源许可证
├── NOTICE                         # 第三方库声明
├── README.md                      # 项目说明文档
├── build.js                       # 构建脚本
├── package.json                   # 根目录包配置
├── package-lock.json              # 依赖锁定文件
├── tsconfig.json                  # TypeScript配置
├── app/                           # Electron客户端（B/S架构不需要）
├── readme_assets/                 # 文档资源
│   ├── demo.gif                   # 演示动画
│   └── images/                    # 说明图片
├── resources/                     # 静态资源
│   └── ui/                        # UI资源
└── servers/                       # 服务器端代码
    ├── fastapi/                   # 后端API服务
    ├── nextjs/                    # 前端Web应用
    └── user_data/                 # 用户数据目录
```

## 2. 后端服务目录结构 (servers/fastapi/)

### 2.1 核心API模块

```
servers/fastapi/
├── api/                           # API核心模块
│   ├── __init__.py
│   ├── main.py                    # FastAPI应用入口
│   ├── config.py                  # 配置管理
│   ├── llm_config.py             # LLM配置
│   ├── models.py                  # 通用数据模型
│   ├── sql_models.py             # 数据库模型
│   ├── utils.py                   # 工具函数
│   ├── validators.py              # 数据验证
│   ├── request_utils.py           # 请求工具
│   ├── routers/                   # 路由模块
│   │   ├── __init__.py
│   │   ├── config/                # 配置路由
│   │   │   ├── __init__.py
│   │   │   └── router.py
│   │   └── presentation/          # 演示文稿路由
│   │       ├── __init__.py
│   │       ├── router.py          # 路由定义
│   │       ├── models.py          # 请求/响应模型
│   │       ├── handlers/          # 请求处理器
│   │       │   ├── __init__.py
│   │       │   ├── decompose_documents.py      # 文档分解
│   │       │   ├── delete_presentation.py      # 删除演示文稿
│   │       │   ├── delete_slide.py             # 删除幻灯片
│   │       │   ├── edit.py                     # 编辑幻灯片
│   │       │   ├── export_as_pptx.py           # 导出PPTX
│   │       │   ├── generate_data.py            # 生成数据
│   │       │   ├── generate_image.py           # 生成图片
│   │       │   ├── generate_presentation_requirements.py # 生成演示需求
│   │       │   ├── generate_research_report.py # 生成研究报告
│   │       │   ├── generate_stream.py          # 流式生成
│   │       │   ├── generate_titles.py          # 生成标题
│   │       │   ├── get_presentation.py         # 获取演示文稿
│   │       │   ├── get_presentations.py        # 获取演示文稿列表
│   │       │   ├── search_icon.py              # 搜索图标
│   │       │   ├── search_image.py             # 搜索图片
│   │       │   ├── update_parsed_document.py   # 更新解析文档
│   │       │   ├── update_presentation_theme.py # 更新主题
│   │       │   ├── update_slide_models.py      # 更新幻灯片模型
│   │       │   ├── upload_files.py             # 上传文件
│   │       │   └── upload_presentation_thumbnail.py # 上传缩略图
│   │       └── mixins/             # 混入类
│   │           └── fetch_presentation_assets.py # 获取演示资源
│   └── services/                  # 服务层
│       ├── __init__.py
│       ├── database.py            # 数据库服务
│       ├── instances.py           # 服务实例
│       ├── logging.py             # 日志服务
│       └── temp_file.py           # 临时文件服务
```

### 2.2 PPT生成核心模块

```
├── ppt_generator/                 # PPT生成器
│   ├── __init__.py
│   ├── generator.py               # 主生成器
│   ├── slide_generator.py         # 幻灯片生成器
│   ├── pptx_presentation_creator.py # PPTX创建器
│   ├── slide_model_utils.py       # 幻灯片模型工具
│   ├── utils.py                   # 工具函数
│   ├── fix_validation_errors.py   # 验证错误修复
│   └── models/                    # 数据模型
│       ├── __init__.py
│       ├── content_type_models.py # 内容类型模型
│       ├── llm_models.py          # LLM模型
│       ├── other_models.py        # 其他模型
│       ├── pptx_models.py         # PPTX模型
│       ├── query_and_prompt_models.py # 查询和提示模型
│       └── slide_model.py         # 幻灯片模型
```

### 2.3 文档和图片处理模块

```
├── document_processor/            # 文档处理器
│   ├── __init__.py
│   └── loader.py                  # 文档加载器
├── image_processor/               # 图片处理器
│   ├── __init__.py
│   ├── chromadb/                  # 向量数据库
│   │   └── chroma.sqlite3
│   ├── icons_finder.py            # 图标查找器
│   ├── icons_vectorstore_utils.py # 图标向量存储工具
│   ├── images_finder.py           # 图片查找器
│   └── utils.py                   # 工具函数
├── graph_processor/               # 图表处理器
│   ├── __init__.py
│   ├── models.py                  # 图表模型
│   └── utils.py                   # 图表工具
├── ppt_config_generator/          # PPT配置生成器
│   ├── __init__.py
│   ├── document_summary_generator.py # 文档摘要生成器
│   ├── models.py                  # 配置模型
│   └── ppt_title_summary_generator.py # 标题摘要生成器
└── research_report/               # 研究报告生成器
    ├── __init__.py
    └── generator.py               # 报告生成器
```

### 2.4 资源和配置文件

```
├── assets/                        # 静态资源
│   ├── icons/                     # 图标库
│   │   ├── bold/                  # 粗体图标
│   │   │   ├── acorn-bold.png
│   │   │   ├── address-book-bold.png
│   │   │   └── ... (1475+ 图标文件)
│   │   └── placeholder.png        # 占位图标
│   ├── icons.json                 # 图标索引
│   ├── icons_vectorstore.json     # 图标向量存储
│   └── images/                    # 图片资源
│       └── placeholder.jpg        # 占位图片
├── fonts/                         # 字体文件
│   ├── Fraunces/
│   │   └── Fraunces-Regular.otf
│   ├── Inria Serif/
│   │   └── InriaSerif-Regular.ttf
│   ├── inter/
│   │   └── Inter.otf
│   ├── Montserrat/
│   │   └── Montserrat-Regular.ttf
│   └── Satoshi/
│       └── Satoshi-Regular.otf
├── tests/                         # 测试文件
│   ├── assets/
│   │   └── impact_of_llms.pdf
│   ├── test_document_decompose.py
│   ├── test_document_upload.py
│   ├── test_generate_image.py
│   ├── test_get_icon.py
│   ├── test_pdf_to_image.py
│   └── test_stream_presentation.py
├── pyproject.toml                 # Python项目配置
├── poetry.lock                    # Poetry依赖锁定
├── poetry.toml                    # Poetry配置
├── server.py                      # 服务器启动脚本
├── server.spec                    # 服务器规格
├── server_autoreload.py           # 自动重载服务器
├── server_test.py                 # 服务器测试
├── debug_server.py                # 调试服务器
├── test.py                        # 测试脚本
├── env_template.txt               # 环境变量模板
├── DEBUG_README.md                # 调试说明
├── ENV_CONFIG_README.md           # 环境配置说明
├── IMAGE_GENERATION_FIX.md        # 图片生成修复说明
├── LLM_CONFIG_README.md           # LLM配置说明
└── NETWORK_ISSUE_FIX.md           # 网络问题修复说明
```

## 3. 前端应用目录结构 (servers/nextjs/)

### 3.1 Next.js应用结构

```
servers/nextjs/
├── app/                           # Next.js 13+ App Router
│   ├── layout.tsx                 # 根布局组件
│   ├── page.tsx                   # 首页
│   ├── globals.css                # 全局样式
│   ├── loading.tsx                # 全局加载组件
│   ├── not-found.tsx              # 404页面
│   ├── providers.tsx              # 全局提供者
│   ├── robots.ts                  # SEO robots配置
│   ├── sitemap.ts                 # 站点地图
│   ├── favicon.ico                # 网站图标
│   ├── fonts/                     # 字体文件
│   │   └── Inter.ttf
│   ├── dashboard/                 # 仪表板页面组
│   │   ├── page.tsx               # 仪表板主页
│   │   ├── loading.tsx            # 加载状态
│   │   ├── api/                   # 仪表板API
│   │   │   └── dashboard.ts
│   │   ├── components/            # 仪表板组件
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── EmptyState.tsx
│   │   │   ├── Header.tsx
│   │   │   ├── PresentationCard.tsx
│   │   │   ├── PresentationList.tsx
│   │   │   └── SortFilter.tsx
│   │   └── types.ts               # 类型定义
│   ├── setting/                   # 设置页面组
│   │   ├── page.tsx
│   │   ├── loading.tsx
│   │   └── SettingPage.tsx
│   └── (presentation-generator)/  # 演示文稿生成器路由组
│       ├── components/            # 核心组件
│       ├── context/               # React Context
│       ├── create/                # 创建页面
│       ├── documents-preview/     # 文档预览页面
│       ├── hooks/                 # 自定义Hooks
│       ├── pdf-maker/             # PDF制作页面
│       ├── presentation/          # 演示页面
│       ├── services/              # API服务
│       ├── store/                 # 状态管理
│       ├── styles/                # 样式文件
│       ├── theme/                 # 主题页面
│       ├── types/                 # 类型定义
│       ├── upload/                # 上传页面
│       └── utils/                 # 工具函数
```

### 3.2 演示文稿生成器详细结构

```
(presentation-generator)/
├── components/                    # 核心组件
│   ├── ChartEditor.tsx            # 图表编辑器
│   ├── CustomThemeSettings.tsx    # 自定义主题设置
│   ├── EditableText.tsx           # 可编辑文本
│   ├── ElementMenu.tsx            # 元素菜单
│   ├── IconsEditor.tsx            # 图标编辑器
│   ├── ImageEditor.tsx            # 图片编辑器
│   ├── LoadingState.tsx           # 加载状态
│   ├── PresentationMode.tsx       # 演示模式
│   ├── Tiptap.tsx                 # 富文本编辑器
│   ├── TypeWriter.tsx             # 打字机效果
│   ├── UserAccount.tsx            # 用户账户
│   ├── slide_config.tsx           # 幻灯片配置
│   ├── slide_layouts/             # 幻灯片布局
│   │   ├── AllChart.tsx           # 图表布局
│   │   ├── NewSlide.tsx           # 新幻灯片
│   │   ├── SlideFooter.tsx        # 幻灯片页脚
│   │   ├── Type1.tsx              # 类型1布局
│   │   ├── Type2.tsx              # 类型2布局
│   │   ├── Type3.tsx              # 类型3布局
│   │   ├── Type4.tsx              # 类型4布局
│   │   ├── Type5.tsx              # 类型5布局
│   │   ├── Type6.tsx              # 类型6布局
│   │   ├── Type7.tsx              # 类型7布局
│   │   ├── Type8.tsx              # 类型8布局
│   │   └── Type9.tsx              # 类型9布局
│   └── mini-slides/               # 缩略图组件
│       ├── MiniCharts.tsx         # 迷你图表
│       ├── MiniTypeWriter.tsx     # 迷你打字机
│       ├── Type1Mini.tsx          # 类型1缩略图
│       ├── Type2Mini.tsx          # 类型2缩略图
│       ├── Type3Mini.tsx          # 类型3缩略图
│       ├── Type4Mini.tsx          # 类型4缩略图
│       ├── Type5Mini.tsx          # 类型5缩略图
│       ├── Type6Mini.tsx          # 类型6缩略图
│       ├── Type7Mini.tsx          # 类型7缩略图
│       ├── Type8Mini.tsx          # 类型8缩略图
│       └── Type9Mini.tsx          # 类型9缩略图
├── context/                       # React Context
│   └── footerContext.tsx          # 页脚上下文
├── create/                        # 创建页面
│   ├── page.tsx                   # 创建主页
│   ├── loading.tsx                # 加载状态
│   ├── types.ts                   # 类型定义
│   └── components/                # 创建页面组件
│       ├── CreatePage.tsx         # 创建页面主组件
│       └── OutlineItem.tsx        # 大纲项组件
├── documents-preview/             # 文档预览页面
│   ├── page.tsx                   # 预览主页
│   ├── loading.tsx                # 加载状态
│   ├── components/                # 预览组件
│   │   ├── DocumentPreviewPage.tsx
│   │   └── MarkdownRenderer.tsx   # Markdown渲染器
│   └── styles/                    # 样式文件
│       └── main.module.css
├── hooks/                         # 自定义Hooks
│   └── use-slide-operations.ts    # 幻灯片操作Hook
├── pdf-maker/                     # PDF制作页面
│   ├── page.tsx
│   └── PdfMakerPage.tsx
├── presentation/                  # 演示页面
│   ├── page.tsx                   # 演示主页
│   ├── loading.tsx                # 加载状态
│   └── components/                # 演示组件
│       ├── Header.tsx             # 头部组件
│       ├── Help.tsx               # 帮助组件
│       ├── Modal.tsx              # 模态框组件
│       ├── PresentationEditor.tsx # 演示编辑器
│       ├── PresentationFooter.tsx # 演示页脚
│       ├── PresentationPage.tsx   # 演示页面主组件
│       ├── SlidesContainer.tsx    # 幻灯片容器
│       ├── SlidesNav.tsx          # 幻灯片导航
│       └── Toolbar.tsx            # 工具栏
├── services/                      # API服务
│   ├── api/                       # API接口
│   │   ├── header.ts              # 头部API
│   │   ├── params.ts              # 参数API
│   │   ├── presentation-generation.ts # 演示生成API
│   │   └── types.ts               # API类型
│   ├── footerService.ts           # 页脚服务
│   └── themeService.ts            # 主题服务
├── store/                         # 状态管理
│   └── themeSlice.ts              # 主题状态切片
├── styles/                        # 样式文件
│   └── themes.css                 # 主题样式
├── theme/                         # 主题页面
│   ├── page.tsx
│   ├── loading.tsx
│   └── ThemePage.tsx
├── types/                         # 类型定义
│   └── slide.ts                   # 幻灯片类型
├── upload/                        # 上传页面
│   ├── page.tsx                   # 上传主页
│   ├── loading.tsx                # 加载状态
│   ├── type.ts                    # 类型定义
│   ├── components/                # 上传组件
│   │   ├── ConfigurationSelects.tsx # 配置选择器
│   │   ├── PromptInput.tsx        # 提示输入
│   │   ├── SupportingDoc.tsx      # 支持文档
│   │   ├── UploadPage.tsx         # 上传页面主组件
│   │   └── UploadSection.tsx      # 上传区域
│   └── styles/                    # 样式文件
│       └── main.module.css
└── utils/                         # 工具函数
    ├── chart.tsx                  # 图表工具
    ├── chartDataTransforms.ts     # 图表数据转换
    ├── imageUtils.ts              # 图片工具
    ├── slideHelpers.ts            # 幻灯片助手
    ├── slideUtils.ts              # 幻灯片工具
    └── themeUtils.ts              # 主题工具
```

### 3.3 通用组件和库

```
├── components/                    # 通用组件
│   ├── Announcement.tsx           # 公告组件
│   ├── BackBtn.tsx               # 返回按钮
│   ├── Home.tsx                  # 首页组件
│   ├── ToolTip.tsx               # 工具提示
│   ├── Wrapper.tsx               # 包装器组件
│   └── ui/                       # UI基础组件
│       ├── accordion.tsx         # 手风琴
│       ├── avatar.tsx            # 头像
│       ├── button.tsx            # 按钮
│       ├── card.tsx              # 卡片
│       ├── command.tsx           # 命令
│       ├── dialog.tsx            # 对话框
│       ├── dropdown-menu.tsx     # 下拉菜单
│       ├── input.tsx             # 输入框
│       ├── label.tsx             # 标签
│       ├── loader.tsx            # 加载器
│       ├── overlay-loader.tsx    # 覆盖加载器
│       ├── popover.tsx           # 弹出框
│       ├── progress-bar.tsx      # 进度条
│       ├── progress.tsx          # 进度
│       ├── radio-group.tsx       # 单选组
│       ├── scroll-area.tsx       # 滚动区域
│       ├── select.tsx            # 选择器
│       ├── separator.tsx         # 分隔符
│       ├── sheet.tsx             # 表单
│       ├── skeleton.tsx          # 骨架屏
│       ├── slider.tsx            # 滑块
│       ├── switch.tsx            # 开关
│       ├── table.tsx             # 表格
│       ├── tabs.tsx              # 标签页
│       ├── textarea.tsx          # 文本域
│       ├── toast.tsx             # 提示
│       ├── toaster.tsx           # 提示器
│       ├── toggle.tsx            # 切换
│       └── tooltip.tsx           # 工具提示
├── hooks/                        # 全局Hooks
│   ├── use-toast.ts              # 提示Hook
│   └── useTypeWriter.ts          # 打字机Hook
├── lib/                          # 核心库
│   ├── api.ts                    # API库
│   └── utils.ts                  # 工具库
├── store/                        # 全局状态管理
│   ├── store.ts                  # 主store
│   └── slices/                   # 状态切片
│       ├── presentationGeneration.ts # 演示生成状态
│       └── presentationGenUpload.ts  # 演示上传状态
├── types/                        # 全局类型
│   ├── global.d.ts               # 全局类型定义
│   └── presentation.ts           # 演示类型
├── utils/                        # 工具函数
│   ├── constant.ts               # 常量
│   └── helpers.ts                # 助手函数
├── public/                       # 公共资源
│   ├── 404.svg                   # 404图标
│   ├── loading.gif               # 加载动画
│   ├── logo-white.png            # 白色Logo
│   ├── Logo.png                  # Logo
│   ├── pdf.svg                   # PDF图标
│   ├── pptx.svg                  # PPTX图标
│   └── report.png                # 报告图标
├── cypress/                      # E2E测试
│   ├── fixtures/                 # 测试数据
│   │   ├── example.json
│   │   ├── example.txt
│   │   └── test-doc.txt
│   └── support/                  # 测试支持
│       ├── commands.ts
│       ├── component-index.html
│       └── component.ts
├── package.json                  # 包配置
├── package-lock.json             # 依赖锁定
├── next.config.mjs               # Next.js配置
├── next-env.d.ts                 # Next.js类型
├── tsconfig.json                 # TypeScript配置
├── tailwind.config.ts            # Tailwind配置
├── postcss.config.mjs            # PostCSS配置
├── components.json               # 组件配置
├── cypress.config.ts             # Cypress配置
└── README.md                     # 项目说明
```

## 4. 核心文件说明

### 4.1 关键配置文件

| 文件名 | 作用 | 重要程度 |
|--------|------|----------|
| `servers/fastapi/api/main.py` | FastAPI应用入口，配置中间件和路由 | ⭐⭐⭐⭐⭐ |
| `servers/nextjs/app/layout.tsx` | Next.js根布局，全局配置 | ⭐⭐⭐⭐⭐ |
| `servers/fastapi/api/sql_models.py` | 数据库模型定义 | ⭐⭐⭐⭐⭐ |
| `servers/fastapi/pyproject.toml` | Python项目依赖和配置 | ⭐⭐⭐⭐ |
| `servers/nextjs/package.json` | Node.js项目依赖和脚本 | ⭐⭐⭐⭐ |

### 4.2 核心业务文件

| 文件名 | 作用 | 重要程度 |
|--------|------|----------|
| `servers/fastapi/ppt_generator/generator.py` | PPT生成主逻辑 | ⭐⭐⭐⭐⭐ |
| `servers/fastapi/ppt_generator/pptx_presentation_creator.py` | PPTX文件创建器 | ⭐⭐⭐⭐⭐ |
| `servers/nextjs/app/(presentation-generator)/components/ChartEditor.tsx` | 图表编辑器 | ⭐⭐⭐⭐ |
| `servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx` | 图片编辑器 | ⭐⭐⭐⭐ |
| `servers/nextjs/app/(presentation-generator)/services/api/presentation-generation.ts` | 前端API服务 | ⭐⭐⭐⭐ |

### 4.3 路由和处理器

| 文件名 | 作用 | 重要程度 |
|--------|------|----------|
| `servers/fastapi/api/routers/presentation/router.py` | API路由定义 | ⭐⭐⭐⭐⭐ |
| `servers/fastapi/api/routers/presentation/handlers/` | 所有业务处理器 | ⭐⭐⭐⭐⭐ |
| `servers/nextjs/app/(presentation-generator)/presentation/page.tsx` | 演示页面路由 | ⭐⭐⭐⭐ |

## 5. 数据流向

### 5.1 文件上传流向

```
用户选择文件 
→ servers/nextjs/app/(presentation-generator)/upload/
→ API调用 servers/nextjs/services/api/presentation-generation.ts
→ 后端接收 servers/fastapi/api/routers/presentation/handlers/upload_files.py
→ 文件存储 servers/fastapi/api/services/temp_file.py
→ 返回文件路径
```

### 5.2 PPT生成流向

```
用户提交生成请求
→ servers/nextjs/app/(presentation-generator)/create/
→ API调用 presentation-generation.ts
→ 后端处理 handlers/generate_presentation_requirements.py
→ AI处理 ppt_generator/generator.py
→ PPTX创建 ppt_generator/pptx_presentation_creator.py
→ 文件存储和返回
```

### 5.3 编辑器交互流向

```
用户编辑操作
→ servers/nextjs/app/(presentation-generator)/components/*Editor.tsx
→ 状态更新 store/slices/
→ API同步 services/api/
→ 后端更新 handlers/edit.py 或 handlers/update_*.py
→ 数据库持久化 api/sql_models.py
```

## 6. 扩展点分析

### 6.1 前端扩展点

- **新增幻灯片布局**: `slide_layouts/` 目录下添加新的布局组件
- **新增编辑器**: `components/` 目录下添加新的编辑器组件
- **新增页面**: `app/` 目录下添加新的页面路由
- **新增UI组件**: `components/ui/` 目录下添加新的基础组件

### 6.2 后端扩展点

- **新增API端点**: `routers/` 目录下添加新的路由和处理器
- **新增数据模型**: `sql_models.py` 中添加新的数据库模型
- **新增业务逻辑**: `handlers/` 目录下添加新的处理器
- **新增AI功能**: `ppt_generator/` 目录下扩展生成逻辑

### 6.3 资源扩展点

- **新增图标**: `assets/icons/` 目录下添加新的图标文件
- **新增字体**: `fonts/` 目录下添加新的字体文件
- **新增模板**: 通过配置文件扩展幻灯片模板

## 7. 部署相关文件

### 7.1 开发环境

- `servers/fastapi/server.py`: 开发服务器启动脚本
- `servers/fastapi/debug_server.py`: 调试服务器
- `servers/nextjs/package.json`: 开发脚本配置

### 7.2 生产环境

- `servers/fastapi/server.spec`: 生产服务器规格
- `servers/fastapi/pyproject.toml`: 生产依赖配置
- `servers/nextjs/next.config.mjs`: 生产构建配置

## 8. 文档和配置

### 8.1 说明文档

- `README.md`: 项目主说明
- `servers/fastapi/DEBUG_README.md`: 调试说明
- `servers/fastapi/ENV_CONFIG_README.md`: 环境配置说明
- `servers/fastapi/LLM_CONFIG_README.md`: LLM配置说明

### 8.2 配置模板

- `servers/fastapi/env_template.txt`: 环境变量模板
- `servers/nextjs/components.json`: UI组件配置
- `servers/nextjs/tailwind.config.ts`: 样式配置

这个目录结构为B/S架构的AI PPT生成系统提供了清晰的组织方式，支持模块化开发和功能扩展。 