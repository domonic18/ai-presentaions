import { LucideIcon } from "lucide-react";
import React from "react";
import {
  BASE_STYLES,
  BUTTON_VARIANTS,
  SIZE_VARIANTS,
  combineStyles,
} from "../../lib/constants/styles";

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
  const classes = combineStyles(
    BASE_STYLES.BUTTON_BASE,
    BUTTON_VARIANTS[variant],
    SIZE_VARIANTS[size],
    className
  );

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
