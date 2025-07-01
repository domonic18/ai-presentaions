// 基础样式组合
export const BASE_STYLES = {
  // 输入框基础样式
  INPUT_BASE: [
    "block w-full rounded-md border transition-all duration-200",
    "text-gray-900 bg-white",
    "placeholder-gray-400",
    "border-gray-300 shadow-sm",
    "focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none",
    "hover:border-gray-400",
    "disabled:bg-gray-50 disabled:text-gray-500 disabled:border-gray-200 disabled:cursor-not-allowed",
  ].join(" "),

  // 输入框错误状态
  INPUT_ERROR: [
    "border-red-300 focus:border-red-500 focus:ring-red-500 focus:ring-opacity-20",
  ].join(" "),

  // 按钮基础样式
  BUTTON_BASE: [
    "inline-flex items-center justify-center font-medium rounded-md transition-all duration-200",
    "focus:outline-none focus:ring-2 focus:ring-offset-2",
    "disabled:opacity-50 disabled:cursor-not-allowed",
    "border",
  ].join(" "),

  // 卡片样式
  CARD: [
    "bg-white rounded-lg shadow-sm border border-gray-200",
    "hover:shadow-md transition-shadow duration-200",
  ].join(" "),

  // 加载动画
  LOADING_SPINNER: ["animate-spin rounded-full border-b-2 border-current"].join(
    " "
  ),

  // 文本样式
  TEXT: {
    LABEL: "block text-sm font-medium text-gray-800",
    ERROR: "text-sm text-red-500 flex items-center",
    MUTED: "text-gray-600",
    HEADING: "text-gray-900 font-semibold",
  },
} as const;

// 按钮变体样式
export const BUTTON_VARIANTS = {
  primary: [
    "bg-blue-600 text-white border-blue-600",
    "hover:bg-blue-700 hover:border-blue-700 hover:shadow-md",
    "focus:ring-blue-500",
    "active:bg-blue-800",
  ].join(" "),
  secondary: [
    "bg-gray-100 text-gray-900 border-gray-200",
    "hover:bg-gray-200 hover:border-gray-300 hover:shadow-sm",
    "focus:ring-gray-500",
    "active:bg-gray-300",
  ].join(" "),
  outline: [
    "border-gray-300 bg-white text-gray-700",
    "hover:bg-gray-50 hover:border-gray-400 hover:text-gray-900 hover:shadow-sm",
    "focus:ring-blue-500 focus:border-blue-500",
    "active:bg-gray-100",
  ].join(" "),
  ghost: [
    "text-gray-700 border-transparent bg-transparent",
    "hover:bg-gray-100 hover:text-gray-900",
    "focus:ring-gray-500 focus:bg-gray-100",
    "active:bg-gray-200",
  ].join(" "),
  danger: [
    "bg-red-600 text-white border-red-600",
    "hover:bg-red-700 hover:border-red-700 hover:shadow-md",
    "focus:ring-red-500",
    "active:bg-red-800",
  ].join(" "),
} as const;

// 尺寸样式
export const SIZE_VARIANTS = {
  sm: "px-3 py-1.5 text-sm min-h-[32px]",
  md: "px-4 py-2 text-sm min-h-[36px]",
  lg: "px-6 py-3 text-base min-h-[40px]",
} as const;

// 布局样式
export const LAYOUT_STYLES = {
  CONTAINER: "max-w-7xl mx-auto px-4 sm:px-6 lg:px-8",
  FLEX_CENTER: "flex items-center justify-center",
  FLEX_BETWEEN: "flex items-center justify-between",
  GRID_RESPONSIVE: "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6",
  FULL_HEIGHT: "min-h-screen",
  PAGE_BACKGROUND: "min-h-screen bg-gray-50",
} as const;

// 工具函数：组合样式类
export const combineStyles = (
  ...styles: (string | undefined | false)[]
): string => {
  return styles.filter(Boolean).join(" ");
};

// 工具函数：条件样式
export const conditionalStyle = (
  condition: boolean,
  trueStyle: string,
  falseStyle = ""
): string => {
  return condition ? trueStyle : falseStyle;
};
