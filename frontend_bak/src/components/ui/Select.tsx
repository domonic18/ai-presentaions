import { ChevronDown } from "lucide-react";
import React from "react";

interface SelectOption {
  value: string;
  label: string;
}

interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  error?: string;
  options: SelectOption[];
  fullWidth?: boolean;
  placeholder?: string;
}

const Select: React.FC<SelectProps> = ({
  label,
  error,
  options,
  fullWidth = false,
  placeholder = "请选择",
  className = "",
  ...props
}) => {
  const selectClasses = [
    "block w-full rounded-md border transition-all duration-200 appearance-none",
    // Ant Design标准：文字颜色和背景
    "text-gray-900 bg-white",
    // Ant Design标准：边框和聚焦状态
    "border-gray-300 shadow-sm",
    "focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none",
    // Ant Design标准：悬停状态
    "hover:border-gray-400",
    // Ant Design标准：禁用状态
    "disabled:bg-gray-50 disabled:text-gray-500 disabled:border-gray-200 disabled:cursor-not-allowed",
    // 内边距，右侧留空间给箭头
    "pl-3 pr-10 py-2.5",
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
      <div className="relative">
        <select className={selectClasses} {...props}>
          {placeholder && (
            <option value="" disabled>
              {placeholder}
            </option>
          )}
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
          <ChevronDown className="h-5 w-5 text-gray-400" />
        </div>
      </div>
      {error && (
        <p className="mt-2 text-sm text-red-500 flex items-center">
          <span className="mr-1">⚠</span>
          {error}
        </p>
      )}
    </div>
  );
};

export default Select;
