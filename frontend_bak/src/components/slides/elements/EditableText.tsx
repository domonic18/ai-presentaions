import React, { useEffect, useRef, useState } from "react";
import { useSelector } from "react-redux";
import { RootState } from "../../../store/store";

interface EditableTextProps {
  slideIndex: number;
  bodyIdx?: number;
  elementId: string;
  type:
    | "title"
    | "heading"
    | "description-body"
    | "description"
    | "heading-description"
    | "info-heading"
    | "info-description";
  content: string;
  isAlignCenter?: boolean;
  onUpdate?: (content: string) => void;
}

const EditableText: React.FC<EditableTextProps> = ({
  elementId,
  type,
  content,
  isAlignCenter = false,
  onUpdate,
}) => {
  const { isStreaming } = useSelector((state: RootState) => state.presentation);
  const { currentColors } = useSelector((state: RootState) => state.theme);

  const [isEditing, setIsEditing] = useState(false);
  const [currentContent, setCurrentContent] = useState(content);
  const elementRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setCurrentContent(content);
  }, [content]);

  const getPlaceholder = () => {
    switch (type) {
      case "title":
        return "输入标题";
      case "heading":
        return "输入小标题";
      case "description-body":
        return "输入描述内容";
      case "description":
        return "输入描述";
      case "heading-description":
        return "输入描述";
      case "info-heading":
        return "输入信息标题";
      case "info-description":
        return "输入信息描述";
      default:
        return "输入文本";
    }
  };

  const getTextStyle = () => {
    const baseStyle =
      "outline-none transition-all duration-200 w-full min-h-[1.2em]";
    switch (type) {
      case "title":
        return `${baseStyle} text-xl sm:text-2xl lg:text-[40px] leading-[36px] lg:leading-[48px] font-bold slide-title`;
      case "heading":
        return `${baseStyle} text-lg sm:text-xl lg:text-[24px] leading-[28px] lg:leading-[32px] font-bold slide-heading`;
      case "description":
      case "description-body":
      case "heading-description":
        return `${baseStyle} text-sm sm:text-base lg:text-[20px] leading-[20px] lg:leading-[30px] font-normal slide-description`;
      default:
        return `${baseStyle} text-sm sm:text-base lg:text-[20px] leading-[20px] lg:leading-[30px] font-normal slide-description`;
    }
  };

  const handleClick = () => {
    if (!isStreaming) {
      setIsEditing(true);
    }
  };

  const handleBlur = () => {
    setIsEditing(false);
    if (onUpdate && currentContent !== content) {
      onUpdate(currentContent);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (elementRef.current) {
        elementRef.current.blur();
      }
    }
  };

  const handleInput = (e: React.FormEvent<HTMLDivElement>) => {
    const target = e.target as HTMLDivElement;
    setCurrentContent(target.textContent || "");
  };

  // 流式生成时的文字效果（简化版）
  if (isStreaming) {
    return (
      <div
        className={`${getTextStyle()} ${isAlignCenter ? "text-center" : ""}`}
        style={{ color: currentColors.text }}
      >
        {currentContent || getPlaceholder()}
      </div>
    );
  }

  return (
    <div
      ref={elementRef}
      className={`${getTextStyle()} ${isAlignCenter ? "text-center" : ""} ${
        isEditing ? "ring-2 ring-blue-500 ring-opacity-50" : ""
      } ${!currentContent ? "text-gray-400" : ""}`}
      contentEditable={!isStreaming}
      suppressContentEditableWarning={true}
      onClick={handleClick}
      onBlur={handleBlur}
      onKeyDown={handleKeyDown}
      onInput={handleInput}
      data-placeholder={getPlaceholder()}
      data-element-id={elementId}
      data-element-type={type}
      style={{
        color: currentContent
          ? currentColors.text
          : currentColors.textSecondary,
        cursor: isStreaming ? "default" : "text",
      }}
    >
      {currentContent || getPlaceholder()}
    </div>
  );
};

export default React.memo(EditableText);
