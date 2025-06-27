import { LucideIcon } from "lucide-react";
import React from "react";
import {
  BASE_STYLES,
  combineStyles,
  conditionalStyle,
} from "../../lib/constants/styles";

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  icon?: LucideIcon;
  iconPosition?: "left" | "right";
  fullWidth?: boolean;
}

const Input: React.FC<InputProps> = ({
  label,
  error,
  icon: Icon,
  iconPosition = "left",
  fullWidth = false,
  className = "",
  ...props
}) => {
  const iconPadding = Icon
    ? iconPosition === "left"
      ? "pl-10 pr-3"
      : "pl-3 pr-10"
    : "px-3";

  const inputClasses = combineStyles(
    BASE_STYLES.INPUT_BASE,
    iconPadding,
    "py-2.5",
    conditionalStyle(!!error, BASE_STYLES.INPUT_ERROR),
    className
  );

  return (
    <div className={fullWidth ? "w-full" : ""}>
      {label && (
        <label className={`${BASE_STYLES.TEXT.LABEL} mb-2`}>{label}</label>
      )}
      <div className="relative">
        {Icon && iconPosition === "left" && (
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <Icon className="h-5 w-5 text-gray-400" />
          </div>
        )}
        <input className={inputClasses} {...props} />
        {Icon && iconPosition === "right" && (
          <div className="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
            <Icon className="h-5 w-5 text-gray-400" />
          </div>
        )}
      </div>
      {error && (
        <p className={`mt-2 ${BASE_STYLES.TEXT.ERROR}`}>
          <span className="mr-1">⚠</span>
          {error}
        </p>
      )}
    </div>
  );
};

export default Input;
