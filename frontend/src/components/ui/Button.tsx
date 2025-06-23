import { LucideIcon } from "lucide-react";
import React from "react";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "outline" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
  icon?: LucideIcon;
  iconPosition?: "left" | "right";
  loading?: boolean;
  children: React.ReactNode;
}

const Button: React.FC<ButtonProps> = ({
  variant = "primary",
  size = "md",
  icon: Icon,
  iconPosition = "left",
  loading = false,
  children,
  className = "",
  disabled,
  ...props
}) => {
  const baseClasses = [
    "inline-flex items-center justify-center font-medium rounded-md transition-all duration-200",
    "focus:outline-none focus:ring-2 focus:ring-offset-2",
    "disabled:opacity-50 disabled:cursor-not-allowed",
    "border", // 确保所有按钮都有边框
  ];

  const variantClasses = {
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
  };

  const sizeClasses = {
    sm: "px-3 py-1.5 text-sm min-h-[32px]",
    md: "px-4 py-2 text-sm min-h-[36px]",
    lg: "px-6 py-3 text-base min-h-[40px]",
  };

  const classes = [
    ...baseClasses,
    variantClasses[variant],
    sizeClasses[size],
    className,
  ].join(" ");

  const iconSize = size === "sm" ? 16 : size === "lg" ? 20 : 18;

  return (
    <button className={classes} disabled={disabled || loading} {...props}>
      {loading ? (
        <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-current mr-2" />
      ) : (
        Icon &&
        iconPosition === "left" && (
          <Icon size={iconSize} className="mr-2 flex-shrink-0" />
        )
      )}
      <span className="flex-1">{children}</span>
      {Icon && iconPosition === "right" && !loading && (
        <Icon size={iconSize} className="ml-2 flex-shrink-0" />
      )}
    </button>
  );
};

export default Button;
