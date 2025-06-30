"use client";

import { useTypewriter } from "@/hooks/useTypewriter";
import React from "react";

interface Type1MiniProps {
  title: string;
  description: string;
  image?: string;
  isSelected?: boolean;
  onClick?: () => void;
  isGenerating?: boolean;
}

// TypeWriter组件，参照Presenton的效果
const MiniTypeWriter: React.FC<{ text: string; isStreaming?: boolean }> = ({
  text,
  isStreaming = false,
}) => {
  const { displayText } = useTypewriter(text, 20, isStreaming);
  return <span>{displayText}</span>;
};

const Type1Mini: React.FC<Type1MiniProps> = ({
  title,
  description,
  image,
  isSelected = false,
  onClick,
  isGenerating = false,
}) => {
  // 显示内容处理 - 参照Presenton的逻辑
  const displayTitle = title || (isGenerating ? "生成中..." : "");
  const displayDescription =
    description || (isGenerating ? "正在生成内容..." : "");

  return (
    <div
      className={`slide-container w-full aspect-video bg-white p-2 flex items-center justify-center rounded-lg text-[6px] border shadow-xl cursor-pointer transition-all duration-200 ${
        isSelected ? "ring-2 ring-blue-500" : "hover:ring-2 hover:ring-gray-200"
      }`}
      onClick={onClick}
    >
      <div className="grid grid-cols-2 gap-2 h-full">
        <div className="flex flex-col justify-center space-y-1">
          {/* 标题 - 参照Presenton的样式 */}
          <div className="font-semibold text-[10px] line-clamp-2 slide-title">
            <MiniTypeWriter text={displayTitle} isStreaming={isGenerating} />
          </div>

          {/* 描述内容 - 参照Presenton的样式 */}
          <div className="text-gray-600 text-[8px] line-clamp-3 slide-description">
            <MiniTypeWriter
              text={displayDescription}
              isStreaming={isGenerating}
            />
          </div>
        </div>

        {/* 图片区域 - 参照Presenton的实现 */}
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
                <div className="text-xs animate-pulse">⟳</div>
              ) : (
                <div className="text-xs">🖼️</div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Type1Mini;
