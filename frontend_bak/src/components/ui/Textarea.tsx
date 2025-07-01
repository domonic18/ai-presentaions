import React from "react";

interface TextareaProps
  extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string;
  error?: string;
  fullWidth?: boolean;
  resize?: "none" | "vertical" | "horizontal" | "both";
}

const Textarea: React.FC<TextareaProps> = ({
  label,
  error,
  fullWidth = false,
  resize = "vertical",
  className = "",
  ...props
}) => {
  const textareaClasses = [
    "block w-full rounded-md border transition-all duration-200",
    // Ant Design标准：文字颜色和背景
    "text-gray-900 bg-white",
    // Ant Design标准：占位符颜色
    "placeholder-gray-400",
    // Ant Design标准：边框和聚焦状态
    "border-gray-300 shadow-sm",
    "focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none",
    // Ant Design标准：悬停状态
    "hover:border-gray-400",
    // Ant Design标准：禁用状态
    "disabled:bg-gray-50 disabled:text-gray-500 disabled:border-gray-200 disabled:cursor-not-allowed",
    // 内边距
    "px-3 py-2.5",
    // 调整大小
    `resize-${resize}`,
    // 错误状态
    error
      ? "border-red-300 focus:border-red-500 focus:ring-red-500 focus:ring-opacity-20"
      : "",
    className,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className={fullWidth ? "w-full" : ""}>
      {label && (
        <label className="block text-sm font-medium text-gray-800 mb-2">
          {label}
        </label>
      )}
      <textarea className={textareaClasses} {...props} />
      {error && (
        <p className="mt-2 text-sm text-red-500 flex items-center">
          <span className="mr-1">⚠</span>
          {error}
        </p>
      )}
    </div>
  );
};

export default Textarea;
