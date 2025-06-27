import React from "react";
import { BASE_STYLES } from "../../lib/constants/styles";
import Button from "../ui/Button";

interface Slide {
  title: string;
  content: string;
  image_url?: string;
}

interface SlideThumbnailListProps {
  slides: Slide[];
  currentSlide: number;
  isGenerating: boolean;
  isViewMode: boolean;
  onSlideSelect: (index: number) => void;
  onRegenerate: () => void;
}

const SlideThumbnailList: React.FC<SlideThumbnailListProps> = ({
  slides,
  currentSlide,
  isGenerating,
  isViewMode,
  onSlideSelect,
  onRegenerate,
}) => {
  return (
    <div className={`${BASE_STYLES.CARD} p-4`}>
      {/* 标题栏 */}
      <div className="flex items-center justify-between mb-4">
        <h3 className={`${BASE_STYLES.TEXT.HEADING} text-sm`}>
          幻灯片 ({slides.length})
        </h3>
        {isGenerating && (
          <div className="text-xs text-blue-600 animate-pulse">生成中...</div>
        )}
        {isViewMode && slides.length === 0 && (
          <div className="text-xs text-gray-500">暂无内容</div>
        )}
      </div>

      {/* 内容区域 */}
      {isViewMode && slides.length === 0 ? (
        // 查看模式且无幻灯片时的提示
        <div className="text-center py-8">
          <div className={`${BASE_STYLES.TEXT.MUTED} text-sm mb-4`}>
            该演示文稿暂无幻灯片内容
          </div>
          <Button
            onClick={onRegenerate}
            variant="primary"
            size="sm"
            className="text-xs"
          >
            生成内容
          </Button>
        </div>
      ) : (
        // 幻灯片缩略图列表
        <div className="space-y-3">
          {slides.map((slide, index) => (
            <SlideThumbnail
              key={index}
              slide={slide}
              index={index}
              isActive={currentSlide === index}
              isGenerating={isGenerating && currentSlide === index}
              onClick={() => onSlideSelect(index)}
            />
          ))}
        </div>
      )}
    </div>
  );
};

// 单个幻灯片缩略图组件
interface SlideThumbnailProps {
  slide: Slide;
  index: number;
  isActive: boolean;
  isGenerating: boolean;
  onClick: () => void;
}

const SlideThumbnail: React.FC<SlideThumbnailProps> = ({
  slide,
  index,
  isActive,
  isGenerating,
  onClick,
}) => {
  return (
    <div
      className={`p-3 rounded-lg cursor-pointer transition-all duration-200 ${
        isActive
          ? "bg-blue-50 border-2 border-blue-200 shadow-sm"
          : "bg-gray-50 border border-gray-200 hover:bg-gray-100 hover:border-gray-300"
      }`}
      onClick={onClick}
    >
      {/* 缩略图标题栏 */}
      <div className="flex items-center justify-between mb-1">
        <div className="text-xs font-medium text-gray-600">{index + 1}</div>
        {isGenerating && (
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
        )}
      </div>

      {/* 幻灯片标题 */}
      <div
        className={`text-sm font-medium ${
          isActive ? "text-blue-900" : "text-gray-900"
        } truncate mb-1`}
      >
        {slide.title || `幻灯片 ${index + 1}`}
      </div>

      {/* 内容预览 */}
      <div
        className={`text-xs ${
          isActive ? "text-blue-700" : "text-gray-500"
        } line-clamp-2 mb-2`}
      >
        {slide.content
          ? `${slide.content.substring(0, 50)}${
              slide.content.length > 50 ? "..." : ""
            }`
          : "内容生成中..."}
      </div>

      {/* 图片指示器 */}
      {slide.image_url && (
        <div className="mt-2">
          <div
            className={`w-full h-12 rounded flex items-center justify-center text-xs ${
              isActive
                ? "bg-gradient-to-r from-blue-100 to-blue-200 text-blue-700"
                : "bg-gradient-to-r from-gray-100 to-gray-200 text-gray-600"
            }`}
          >
            📷 图片
          </div>
        </div>
      )}
    </div>
  );
};

export default SlideThumbnailList;
