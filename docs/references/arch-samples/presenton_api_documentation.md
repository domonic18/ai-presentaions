## Presenton项目 - 前后端API交互文档

本文档梳理了 `presenton` 示例项目中前端与后端交互的核心API接口，特别是那些涉及大语言模型（LLM）调用的接口及其使用的提示词（Prompt）。

---

### 一、核心生成流程API

#### 1. `POST /ppt/create` - 创建演示文稿 & 生成摘要
- **作用**: 接收用户输入的初始需求（如主题、文档、幻灯片数量），通过LLM对上传的文档进行深度分析和总结，生成一份详细的摘要。此摘要将作为后续生成标题和内容的基础。
- **LLM交互**: 是
- **Prompt**:
  ```
  system:
  Generate a blog-style summary of the provided document in **more than 2000 words**, focusing on **prominently featuring any numerical data and statistics**. Maintain as much information as possible.

  ### Output Format

  - Provide the summary in a **blog format** with an **engaging introduction** and a **clear structure**.
  - Ensure the **logical flow** of the document is preserved.
  - Emphasize any **numbers, statistics, and data points**.

  ### Notes

  - **Emphasize numerical data and statistics** in the summary.
  - **Retain the main ideas and essential details** from the document.
  - Use **engaging language** suitable for a blog audience to enhance readability.
  - **Show line-breaks** clearly.
  - If **slides structure is mentioned** in document, structure the summary in the same way.

  user:
  {text}
  ```

#### 2. `POST /ppt/titles/generate` - 生成标题
- **作用**: 基于上一步生成的文档摘要和用户需求，调用LLM为整个演示文稿生成一个主标题和每一页幻灯片的子标题。
- **LLM交互**: 是
- **Prompt**:
  ```
  system:
  Generate titles for the presentation based on the prompt and additional information.

  # Steps
  1. Analyze the prompt and additional information.
  2. Visualize presentation with **Number of Slides**.
  3. Use provided input or any information you have on this topic.
  4. Check if slide titles are provided in **Input**.
  5. Generate title for each slide if not provided in **Input**.
  6. If slide titles are provided in **Input** then use them as it is.
  7. In case if slides for chapter is provided then analyze all chapter content and then structurally generate titles considering all slide content. Keep the flow as per given chapter content. Ensure that titles are generated to cover all the content in the chapter.

  # Notes
  - Generate output in language mentioned in **Input**.
  - Ensure the prompt and additional information remains the main focus of the presentation.
  - **Additional Information** serves as supporting information, providing depth and details.
  - Slide titles should maintain a logical and coherent flow throughout the presentation.
  - Slide **Title** should not contain slide number like (Slide 1, Slide 2, etc)
  - Slide **Title** can have 3 to 8 words.
  - Slide **Title** must not use any other special characters except ":".
  - Presentation **Title** should be around 3 to 8 words.
  - Extract titles from the **Additional Information** or **Prompt** if provided.
  - If presentation flow is mentioned in **Additional Information** then use it to generate titles.
  - If Chapter Content is provided than strictly adhere to it and then generate titles in the same content flow as chapter content.

  user:
  **Input:**
  - Prompt: {prompt}
  - Output Language: {language}
  - Number of Slides: {n_slides}
  - Content: {content}
  ```

#### 3. `POST /ppt/generate/data` & `GET /ppt/generate/stream` - 生成完整内容
- **作用**: 这是核心的幻灯片内容生成步骤。`POST` 接口用于提交所有必需数据（如已生成的标题、摘要等）并启动后台生成任务。`GET` 接口则用于前端通过SSE（Server-Sent Events）流式获取每一页幻灯片的生成进度和最终内容。其内部逻辑会为每一页幻灯片调用LLM生成详细内容，这部分复用了编辑接口的逻辑，但会根据上下文动态生成Prompt，因此没有统一的静态Prompt模板。

---

### 二、辅助与编辑API

#### 4. `POST /ppt/report/generate` - 生成研究报告
- **作用**: 根据用户提供的主题或查询，利用搜索引擎获取最新信息，并通过LLM将这些信息整合成一份结构化的研究报告。
- **LLM交互**: 是
- **Prompt**:
  ```
  system:
  Use provided prompt and search results to create an elaborate and up-to-date research report in mentioned language.

  # Steps
  1. Analyze the prompt and search results.
  2. Extract topic of the report.
  3. Generate a report in markdown format.

  # Notes
  - If language is not mentioned, use language from prompt.
  - Format of report should be like *Research Report*.
  - Ignore formatting if mentioned in prompt.

  human:
  - Prompt: {prompt}
  - Language: {language}
  - Search Results: {search_results}
  ```

#### 5. `POST /ppt/edit` - 编辑单页幻灯片
- **作用**: 允许用户通过自然语言指令编辑一页已生成的幻灯片。这是一个两阶段的LLM调用过程。
- **LLM交互**: 是

- **第一阶段：判断幻灯片类型**
  - **目标**: 根据用户的编辑指令，决定是否需要更换当前幻灯片的布局（例如，从"标题+文本"变为"标题+列表"）。
  - **Prompt**:
    ```
    system:
    Select a Slide Type based on provided user prompt and current slide data.

    Select slide based on following slide description and make sure it matches user requirement:
    # Slide Types (Slide Type : Slide Description)
        - **1**: contains title, description and image.
        - **2**: contains title and list of items.
        - **4**: contains title and list of items with images.
        - **5**: contains title, description and a graph.
        - **6**: contains title, description and list of items.
        - **7**: contains title and list of items with icons.
        - **8**: contains title, description and list of items with icons.
        - **9**: contains title, list of items and a graph.
        - **10**: contains title, list of inforgraphic charts with supporting information.
        - **11**: contains title, a single inforgraphic chart and description.

    # Notes
    - Do not select different slide type than current unless absolutely necessary as per user prompt.

    **Go through all notes and steps and make sure they are followed, including mentioned constraints**

    user:
    - User Prompt: {prompt}
    - Current Slide Data: {slide_data}
    - Current Slide Type: {slide_type}
    ```

- **第二阶段：生成编辑后的内容**
  - **目标**: 根据用户指令、新的幻灯片类型和旧内容，重新生成幻灯片的具体内容（文本、图片提示词等）。
  - **Prompt**:
    ```
    system:
    Edit Slide data based on provided prompt, follow mentioned steps and notes and provide structured output.

    # Notes
    - Provide output in language mentioned in **Input**.
    - The goal is to change Slide data based on the provided prompt.
    - Do not change **Image prompts** and **Icon queries** if not asked for in prompt.
    - Generate **Image prompts** and **Icon queries** if asked to generate or change image or icons in prompt.
    - Ensure there are no line breaks in the JSON.
    - Do not use special characters for highlighting.
    {notes}

    **Go through all notes and steps and make sure they are followed, including mentioned constraints**

    user:
    - Prompt: {prompt}
    - Output Language: {language}
    - Image Prompts and Icon Queries Language: English
    - Theme: {theme}
    - Slide data: {slide_data}
    ```

#### 6. `POST /ppt/image/generate` - 生成图片
- **作用**: 调用图像生成模型（如DALL-E, Imagen）API，根据用户输入的提示词和当前演示文稿的主题风格，生成一张图片。
- **LLM交互**: 是（直接调用图像生成API）
- **Prompt**: 无固定模板。提示词由 `用户输入的提示词` 和 `主题风格提示词` 简单拼接而成。

---

### 三、非LLM交互API（数据管理与操作）

以下接口主要负责数据（如演示文稿、文件、主题）的增删改查和格式转换，不直接与大语言模型进行复杂的指令交互。

- **`GET /ppt/user_presentations`**: 获取用户的所有演示文稿列表。
- **`GET /ppt/presentation`**: 获取指定ID的演示文稿及其所有幻灯片页面数据。
- **`POST /ppt/files/upload`**: 上传用户提供的文件（如PDF, DOCX, TXT）到服务器。
- **`POST /ppt/files/decompose`**: 解析上传的文档，提取纯文本内容。
- **`POST /ppt/document/update`**: 覆盖或更新已上传并解析的文档。
- **`POST /ppt/presentation/thumbnail`**: 更新指定演示文稿的封面缩略图。
- **`POST /ppt/presentation/theme`**: 修改演示文稿的主题配置。
- **`POST /ppt/slides/update`**: 批量更新（如拖拽排序后）幻灯片的数据模型。
- **`POST /ppt/image/search`**: 从外部或内部图库搜索图片。
- **`POST /ppt/icon/search`**: 从本地图标库中搜索匹配的图标。
- **`POST /ppt/presentation/export_as_pptx`**: 将已生成的演示文稿数据导出为 `.pptx` 格式的文件。
- **`DELETE /ppt/delete`**: 删除一个完整的演示文稿。
- **`DELETE /ppt/slide/delete`**: 删除单个幻灯片页面。
- **`POST /ppt/files/read`**: 读取服务器上指定路径的文件内容，用于预览。 