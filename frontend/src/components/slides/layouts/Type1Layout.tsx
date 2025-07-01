"use client";

import React from "react";
import { useSelector } from "react-redux";
import { RootState } from "../../../store/store";
import { SlideProperties } from "../../../types/slide";

interface Type1LayoutProps {
  title: string;
  description: string;
  slideId: string;
  images: string[];
  slideIndex: number;
  image_prompts?: string[];
  properties?: SlideProperties | null;
}

const Type1Layout: React.FC<Type1LayoutProps> = ({
  title,
  description,
  images,
  slideId,
  slideIndex,
  image_prompts,
}) => {
  const { currentColors } = useSelector((state: RootState) => state.theme);

  return (
    <div
      className="slide-container w-full rounded-sm max-w-[1280px] shadow-lg px-3 sm:px-12 lg:px-20 py-[10px] sm:py-[40px] lg:py-[86px] max-h-[720px] flex items-center aspect-video bg-white relative z-20"
      data-slide-element
      data-slide-id={slideId}
      data-slide-index={slideIndex}
      data-slide-type="1"
      data-element-type="slide-container"
      data-element-id={`slide-${slideIndex}-container`}
      style={{
        fontFamily: "Inter, sans-serif",
        backgroundColor: currentColors.surface,
        color: currentColors.text,
      }}
    >
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-3 sm:gap-8 md:gap-12 lg:gap-16 w-full">
        <div className="flex flex-col w-full items-start justify-center space-y-1 md:space-y-2 lg:space-y-6">
          <h1 className="text-xl sm:text-2xl lg:text-[40px] leading-[36px] lg:leading-[48px] font-bold slide-title">
            {title || "输入标题"}
          </h1>
          <p className="text-sm sm:text-base lg:text-[20px] leading-[20px] lg:leading-[30px] font-normal slide-description">
            {description || "输入描述内容"}
          </p>
        </div>

        <div className="w-full aspect-video bg-gray-100 rounded-lg overflow-hidden relative">
          {images[0] ? (
            <img
              src={images[0]}
              alt={title}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center">
              <div className="text-center text-gray-400">
                <div className="text-4xl mb-2">🖼️</div>
                <p>{image_prompts?.[0] || "点击添加图片"}</p>
              </div>
            </div>
          )}
        </div>
      </div>

      <div
        className="absolute bottom-4 right-4 text-xs opacity-30"
        style={{ color: currentColors.textSecondary }}
      >
        Powered by AI
      </div>
    </div>
  );
};

export default Type1Layout;
