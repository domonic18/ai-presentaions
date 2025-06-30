"use client";

import React from "react";

interface Type1MiniProps {
  title: string;
  description: string;
  image?: string;
  isSelected?: boolean;
  onClick?: () => void;
  isGenerating?: boolean;
}

const Type1Mini: React.FC<Type1MiniProps> = ({
  title,
  description,
  image,
  isSelected = false,
  onClick,
  isGenerating = false,
}) => {
  // 显示内容处理
  const displayTitle = title || "正在生成标题...";
  const displayDescription = description || "正在生成内容...";

  return (
    <div
      className={`slide-container w-full aspect-video bg-white p-2 flex items-center justify-center rounded-lg text-[6px] border shadow-sm cursor-pointer transition-all duration-200 ${
        isSelected
          ? "border-blue-500 shadow-lg ring-2 ring-blue-500 ring-opacity-50"
          : "border-gray-300 hover:border-gray-400 hover:shadow-md"
      } ${isGenerating ? "animate-pulse" : ""}`}
      onClick={onClick}
    >
      <div className="grid grid-cols-2 gap-2 h-full w-full">
        <div className="flex flex-col justify-center space-y-1">
          {/* 标题 */}
          <div
            className={`font-semibold text-[8px] line-clamp-2 slide-title transition-colors duration-200 ${
              isGenerating
                ? "text-blue-600"
                : title
                ? "text-gray-900"
                : "text-gray-400"
            }`}
          >
            {displayTitle}
          </div>

          {/* 描述内容 */}
          <div
            className={`text-[6px] line-clamp-3 slide-description transition-colors duration-200 ${
              isGenerating
                ? "text-blue-500"
                : description
                ? "text-gray-600"
                : "text-gray-400"
            }`}
          >
            {displayDescription}
          </div>
        </div>

        {/* 图片区域 */}
        <div className="bg-gray-100 rounded-sm overflow-hidden">
          {image ? (
            <img
              src={image}
              alt={displayTitle}
              className="w-full h-full object-cover"
              onError={(e) => {
                // 图片加载失败时的处理
                const target = e.target as HTMLImageElement;
                target.style.display = "none";
                target.parentElement!.innerHTML =
                  '<div class="w-full h-full flex items-center justify-center text-gray-400"><div class="text-xs">🖼️</div></div>';
              }}
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center text-gray-400">
              {isGenerating ? (
                <div className="text-xs animate-spin">⟳</div>
              ) : (
                <div className="text-xs">🖼️</div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* 生成状态指示器 */}
      {isGenerating && (
        <div className="absolute top-1 right-1 w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
      )}
    </div>
  );
};

export default Type1Mini;
