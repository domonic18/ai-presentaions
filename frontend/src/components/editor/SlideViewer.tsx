import Image from "next/image";
import React from "react";
import { BASE_STYLES } from "../../lib/constants/styles";
import Button from "../ui/Button";

interface Slide {
  title: string;
  content: string;
  image_url?: string;
}

interface SlideViewerProps {
  slides: Slide[];
  currentSlide: number;
  isGenerating: boolean;
  onSlideChange: (index: number) => void;
}

const SlideViewer: React.FC<SlideViewerProps> = ({
  slides,
  currentSlide,
  isGenerating,
  onSlideChange,
}) => {
  const handlePrevious = () => {
    onSlideChange(Math.max(0, currentSlide - 1));
  };

  const handleNext = () => {
    onSlideChange(Math.min(slides.length - 1, currentSlide + 1));
  };

  if (slides.length === 0) {
    return (
      <div className={`${BASE_STYLES.CARD} p-6`}>
        <div className="text-center py-16">
          <div className="text-gray-400 text-lg mb-2">暂无幻灯片内容</div>
          <p className="text-gray-500 text-sm">等待生成完成或选择其他操作</p>
        </div>
      </div>
    );
  }

  const currentSlideData = slides[currentSlide];

  return (
    <div className={`${BASE_STYLES.CARD} p-6`}>
      {/* 幻灯片标题栏 */}
      <div className="mb-4 flex items-center justify-between">
        <h2 className={`${BASE_STYLES.TEXT.HEADING} text-lg`}>
          幻灯片 {currentSlide + 1}
        </h2>
        <div className={`${BASE_STYLES.TEXT.MUTED} text-sm`}>
          {currentSlide + 1} / {slides.length}
        </div>
      </div>

      {/* 幻灯片内容区域 */}
      <div className="bg-gray-50 rounded-lg p-8 min-h-[500px]">
        <div className="text-center">
          {/* 幻灯片标题 */}
          <h1 className="text-2xl font-bold text-gray-900 mb-8">
            {currentSlideData?.title}
            {isGenerating && currentSlide < slides.length && (
              <span className="animate-pulse text-blue-500">|</span>
            )}
          </h1>

          {/* 幻灯片内容 */}
          <div className="text-left max-w-2xl mx-auto">
            <div className="text-gray-700 leading-relaxed whitespace-pre-wrap">
              {currentSlideData?.content}
              {isGenerating && currentSlide < slides.length && (
                <span className="animate-pulse text-blue-500">|</span>
              )}
            </div>

            {/* 幻灯片图片 */}
            {currentSlideData?.image_url && (
              <div className="mt-8">
                <Image
                  src={currentSlideData.image_url}
                  alt="幻灯片图片"
                  width={400}
                  height={300}
                  className="w-full max-w-md mx-auto rounded-lg shadow-sm"
                  onError={(e) => {
                    const target = e.target as HTMLImageElement;
                    target.src =
                      "https://via.placeholder.com/400x300/f3f4f6/9ca3af?text=图片加载中";
                  }}
                />
              </div>
            )}
          </div>
        </div>
      </div>

      {/* 导航控制 */}
      <div className="flex justify-between items-center mt-6">
        <Button
          variant="outline"
          onClick={handlePrevious}
          disabled={currentSlide === 0}
          className="hover:border-gray-400"
        >
          上一页
        </Button>

        {/* 幻灯片指示器 */}
        <div className="flex space-x-2">
          {slides.map((_, index) => (
            <button
              key={index}
              className={`w-3 h-3 rounded-full transition-all duration-200 hover:scale-110 ${
                currentSlide === index
                  ? "bg-blue-600 shadow-md"
                  : "bg-gray-300 hover:bg-gray-400"
              }`}
              onClick={() => onSlideChange(index)}
              aria-label={`跳转到第${index + 1}页`}
            />
          ))}
        </div>

        <Button
          variant="outline"
          onClick={handleNext}
          disabled={currentSlide === slides.length - 1}
          className="hover:border-gray-400"
        >
          下一页
        </Button>
      </div>
    </div>
  );
};

export default SlideViewer;
