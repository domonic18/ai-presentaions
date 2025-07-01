import { AlertCircle, CheckCircle, Loader2, XCircle } from "lucide-react";
import React from "react";
import { STATUS_MESSAGES } from "../../lib/constants";
import { BASE_STYLES, combineStyles } from "../../lib/constants/styles";

export type GenerationStatus =
  | "idle"
  | "preparing"
  | "connecting"
  | "generating"
  | "completed"
  | "error";

interface GenerationStatusProps {
  status: GenerationStatus;
  message?: string;
  error?: string;
  className?: string;
}

const GenerationStatus: React.FC<GenerationStatusProps> = ({
  status,
  message,
  error,
  className = "",
}) => {
  const getStatusIcon = () => {
    switch (status) {
      case "preparing":
      case "connecting":
      case "generating":
        return <Loader2 className={`h-4 w-4 ${BASE_STYLES.LOADING_SPINNER}`} />;
      case "completed":
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case "error":
        return <XCircle className="h-4 w-4 text-red-500" />;
      default:
        return <AlertCircle className="h-4 w-4 text-gray-400" />;
    }
  };

  const getStatusMessage = () => {
    if (error) return error;
    if (message) return message;

    switch (status) {
      case "preparing":
        return STATUS_MESSAGES.GENERATION.PREPARING;
      case "connecting":
        return STATUS_MESSAGES.GENERATION.CONNECTING;
      case "generating":
        return STATUS_MESSAGES.GENERATION.GENERATING_CONTENT;
      case "completed":
        return STATUS_MESSAGES.GENERATION.COMPLETED;
      default:
        return "";
    }
  };

  const getStatusColor = () => {
    switch (status) {
      case "preparing":
      case "connecting":
      case "generating":
        return "text-blue-600";
      case "completed":
        return "text-green-600";
      case "error":
        return "text-red-600";
      default:
        return "text-gray-600";
    }
  };

  if (status === "idle") {
    return null;
  }

  return (
    <div
      className={combineStyles(
        "flex items-center space-x-2 p-3 rounded-md border",
        status === "error"
          ? "bg-red-50 border-red-200"
          : "bg-blue-50 border-blue-200",
        className
      )}
    >
      {getStatusIcon()}
      <span className={`text-sm font-medium ${getStatusColor()}`}>
        {getStatusMessage()}
      </span>
    </div>
  );
};

export default GenerationStatus;
