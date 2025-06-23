# 前端UI组件样式规范 - Ant Design标准

## 设计系统概述

本项目遵循Ant Design设计语言，确保用户界面的一致性、可访问性和专业性。

## 核心设计原则

### 1. 色彩系统

#### 文字颜色
- **主要文字**: `text-gray-900` - 深灰色，确保清晰可读
- **次要文字**: `text-gray-600` - 中灰色，用于辅助信息
- **描述文字**: `text-gray-500` - 浅灰色，用于提示信息
- **标签文字**: `text-gray-800` - 深灰色，用于表单标签
- **链接文字**: `text-blue-600` + `hover:text-blue-500`

#### 占位符颜色
- **统一占位符**: `placeholder-gray-400` - 保证占位符可见但不抢夺主要内容

#### 背景色
- **输入框背景**: `bg-white` - 白色背景，确保内容清晰
- **禁用状态**: `disabled:bg-gray-50` - 浅灰背景表示不可操作

### 2. 边框和状态

#### 默认状态
- **边框颜色**: `border-gray-300`
- **边框样式**: `border rounded-md`
- **阴影**: `shadow-sm`

#### 聚焦状态
- **边框**: `focus:border-blue-500`
- **环形高亮**: `focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20`
- **轮廓**: `focus:outline-none`

#### 悬停状态
- **边框**: `hover:border-gray-400`

#### 错误状态
- **边框**: `border-red-300 focus:border-red-500 focus:ring-red-500`
- **文字**: `text-red-500`

### 3. 间距和尺寸

#### 内边距
- **输入框**: `px-3 py-2.5`
- **带图标输入框**: `pl-10 pr-3` 或 `pl-3 pr-10`

#### 外边距
- **标签间距**: `mb-2`
- **错误信息间距**: `mt-2`

#### 最小高度
- **输入框**: 自动适应内容 + 内边距
- **按钮**: `min-h-[32px]` (sm), `min-h-[36px]` (md), `min-h-[40px]` (lg)

### 4. 过渡动画

#### 统一过渡
- **所有交互元素**: `transition-all duration-200`
- **颜色变化**: `transition-colors duration-200`

## 组件规范

### Input 组件
```css
/* 基础样式 */
block w-full rounded-md border transition-all duration-200
text-gray-900 bg-white placeholder-gray-400
border-gray-300 shadow-sm
focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none
hover:border-gray-400
disabled:bg-gray-50 disabled:text-gray-500 disabled:border-gray-200 disabled:cursor-not-allowed
```

### Button 组件
```css
/* 主要按钮 */
bg-blue-600 text-white border-blue-600
hover:bg-blue-700 hover:border-blue-700 hover:shadow-md
focus:ring-blue-500
active:bg-blue-800

/* 次要按钮 */
bg-gray-100 text-gray-900 border-gray-200
hover:bg-gray-200 hover:border-gray-300 hover:shadow-sm
focus:ring-gray-500
active:bg-gray-300
```

### Select 组件
```css
/* 基础样式 */
block w-full rounded-md border transition-all duration-200 appearance-none
text-gray-900 bg-white
border-gray-300 shadow-sm
focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none
hover:border-gray-400
```

### Textarea 组件
```css
/* 基础样式 */
block w-full rounded-md border transition-all duration-200
text-gray-900 bg-white placeholder-gray-400
border-gray-300 shadow-sm
focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none
hover:border-gray-400
resize-vertical
```

## 可访问性要求

### 1. 色彩对比度
- 文字与背景的对比度必须达到 WCAG AA 标准（4.5:1）
- 重要交互元素的对比度应达到 AAA 标准（7:1）

### 2. 键盘导航
- 所有交互元素必须支持键盘访问
- Tab 键顺序必须符合逻辑
- 聚焦状态必须清晰可见

### 3. 屏幕阅读器
- 所有表单元素必须有明确的标签
- 错误信息必须与相关输入框关联
- 状态变化必须能被屏幕阅读器感知

## 禁止事项

### 1. 绝对禁止
- ❌ 使用浅灰色作为输入框文字颜色（如 `text-gray-400`、`text-gray-500`）
- ❌ 输入框文字颜色与占位符颜色相同
- ❌ 缺少聚焦状态样式
- ❌ 缺少错误状态样式
- ❌ 硬编码颜色值

### 2. 必须遵循
- ✅ 输入框文字必须使用 `text-gray-900`
- ✅ 占位符必须使用 `placeholder-gray-400`
- ✅ 标签文字必须使用 `text-gray-800`
- ✅ 所有交互元素必须有过渡动画
- ✅ 必须提供悬停和聚焦状态

## 组件使用示例

### 正确的Input使用
```tsx
<Input
  label="邮箱地址"
  type="email"
  placeholder="请输入邮箱地址"
  error={errors.email?.message}
  className="w-full"
/>
```

### 正确的Select使用
```tsx
<Select
  label="选择语言"
  options={languageOptions}
  placeholder="请选择语言"
  error={errors.language?.message}
  className="w-full"
/>
```

### 正确的Textarea使用
```tsx
<Textarea
  label="内容描述"
  placeholder="请输入详细描述"
  rows={4}
  error={errors.description?.message}
  className="w-full"
/>
```

## 开发检查清单

### 创建新组件时
- [ ] 文字颜色使用 `text-gray-900`
- [ ] 占位符颜色使用 `placeholder-gray-400`
- [ ] 实现聚焦状态样式
- [ ] 实现悬停状态样式
- [ ] 实现错误状态样式
- [ ] 实现禁用状态样式
- [ ] 添加过渡动画
- [ ] 支持键盘导航
- [ ] 提供无障碍支持

### 代码审查时
- [ ] 检查文字对比度
- [ ] 验证交互状态
- [ ] 测试键盘导航
- [ ] 确认错误处理
- [ ] 验证响应式布局

## 工具和资源

### 开发工具
- Tailwind CSS IntelliSense
- WCAG Color Contrast Checker
- axe DevTools (无障碍检查)

### 参考资源
- [Ant Design 官方文档](https://ant.design/)
- [WCAG 2.1 指南](https://www.w3.org/WAI/WCAG21/Understanding/)
- [Tailwind CSS 文档](https://tailwindcss.com/docs)

---

**严格遵循这些规范，确保用户界面的一致性和可访问性。** 