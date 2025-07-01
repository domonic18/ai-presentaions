// 幻灯片类型定义 - 基于Presenton项目
export interface SlideContent {
  title: string;
  body: string | SlideBodyItem[];
  description?: string;
  image_prompts?: string[];
  icon_queries?: string[];
  graph?: Chart;
}

export interface SlideBodyItem {
  title: string;
  description: string;
  bullets?: string[];
}

export interface Chart {
  title: string;
  type: "bar" | "line" | "pie" | "area";
  data: {
    categories: string[];
    values: number[];
    series?: ChartSeries[];
  };
  settings?: ChartSettings;
}

export interface ChartSeries {
  name: string;
  data: number[];
  color?: string;
}

export interface ChartSettings {
  showLegend?: boolean;
  showGrid?: boolean;
  showLabels?: boolean;
  colors?: string[];
}

export interface SlideProperties {
  alignment?: "left" | "center" | "right";
  backgroundColor?: string;
  textColor?: string;
  fontSize?: "small" | "medium" | "large";
}

export interface Slide {
  id: string;
  index: number;
  type: number; // 1-9 对应不同的布局类型
  content: SlideContent;
  images?: string[];
  icons?: string[];
  properties?: SlideProperties;
  design_index?: number;
  presentation_id: string;
  created_at?: string;
  updated_at?: string;
}

// 演示文稿类型
export interface Presentation {
  id: string;
  title: string;
  description?: string;
  language?: string;
  theme?: PresentationTheme;
  thumbnail?: string;
  slide_count?: number;
  created_at: string;
  updated_at: string;
  user_id: string;
}

export interface PresentationTheme {
  name: ThemeType;
  colors: ThemeColors;
}

export type ThemeType =
  | "light"
  | "dark"
  | "cream"
  | "royal_blue"
  | "faint_yellow"
  | "light_red"
  | "dark_pink"
  | "custom";

export interface ThemeColors {
  primary: string;
  secondary: string;
  background: string;
  surface: string;
  text: string;
  textSecondary: string;
  accent: string;
  border: string;
}

// 完整的演示文稿数据结构
export interface PresentationData {
  presentation: Presentation;
  slides: Slide[];
}

// 流式生成相关类型
export interface StreamEvent {
  type: "chunk" | "complete" | "closing" | "error";
  data?: Record<string, unknown>;
  chunk?: string;
  presentation?: PresentationData;
  error?: string;
}

// 新建幻灯片时的布局类型选项
export interface SlideLayoutOption {
  type: number;
  name: string;
  description: string;
  icon: string;
}

// 幻灯片编辑相关
export interface SlideEditRequest {
  slideId: string;
  slideIndex: number;
  prompt: string;
}

export interface SlideUpdateData {
  content?: Partial<SlideContent>;
  properties?: Partial<SlideProperties>;
  design_index?: number;
}
