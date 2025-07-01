import React from "react";
import { useSelector } from "react-redux";
import { RootState } from "../../../store/store";
import { SlideBodyItem } from "../../../types/slide";

interface Type4LayoutProps {
  title: string;
  slideId: string;
  slideIndex: number;
  body: SlideBodyItem[];
  images?: string[];
  image_prompts?: string[];
}

const Type4Layout: React.FC<Type4LayoutProps> = ({
  title,
  slideId,
  slideIndex,
  body,
  images = [],
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  image_prompts = [],
}) => {
  const { currentColors } = useSelector((state: RootState) => state.theme);

  return (
    <div
      className="slide-container w-full rounded-sm max-w-[1280px] shadow-lg px-3 sm:px-12 lg:px-20 py-[10px] sm:py-[40px] lg:py-[86px] max-h-[720px] aspect-video bg-white relative z-20"
      data-slide-element
      data-slide-id={slideId}
      data-slide-index={slideIndex}
      data-slide-type="4"
      data-element-type="slide-container"
      data-element-id={`slide-${slideIndex}-container`}
      style={{
        fontFamily: "Inter, sans-serif",
        backgroundColor: currentColors.surface,
        color: currentColors.text,
      }}
    >
      <div className="flex flex-col space-y-6 w-full h-full">
        {/* 标题 */}
        <h1 className="text-xl sm:text-2xl lg:text-[40px] leading-[36px] lg:leading-[48px] font-bold slide-title text-center">
          {title || "输入标题"}
        </h1>

        {/* 图文混排布局 */}
        <div className="flex-1 flex flex-col lg:flex-row gap-6">
          {/* 文字内容 */}
          <div className="flex-1 space-y-4">
            {body.length > 0 ? (
              body.map((item, index) => (
                <div key={index} className="space-y-2">
                  <h3 className="text-lg sm:text-xl font-semibold text-gray-800">
                    {item.title}
                  </h3>
                  <p className="text-sm sm:text-base text-gray-600 leading-relaxed">
                    {item.description}
                  </p>
                </div>
              ))
            ) : (
              <p className="text-gray-400">点击添加内容</p>
            )}
          </div>

          {/* 图片区域 */}
          <div className="flex-1 flex items-center justify-center">
            {images.length > 0 ? (
              <img
                src={images[0]}
                alt="Slide illustration"
                className="max-w-full max-h-full object-contain rounded-lg"
              />
            ) : (
              <div className="w-full h-64 bg-gray-100 rounded-lg flex items-center justify-center">
                <p className="text-gray-400">图片正在生成中...</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* 页脚 */}
      <div
        className="absolute bottom-4 right-4 text-xs opacity-30"
        style={{ color: currentColors.textSecondary }}
      >
        Powered by AI
      </div>
    </div>
  );
};

export default Type4Layout;
