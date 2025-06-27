"use client";

import React from "react";
import Type1Layout from "./layouts/Type1Layout";

interface SlideData {
  id: string;
  slide_index: number;
  layout_type: number;
  content: {
    title?: string;
    body?: string;
    [key: string]: unknown;
  };
  styles: Record<string, unknown>;
  images?: string[];
  icons?: string[];
  properties?: {
    design_index?: number;
    image_position?: string;
  };
}

interface SlideContentProps {
  slide: SlideData;
  slideIndex: number;
  onContentUpdate?: (field: string, value: string | string[]) => void;
  currentColors?: {
    fontFamily?: string;
    primary?: string;
    secondary?: string;
    background?: string;
  };
}

const SlideContent: React.FC<SlideContentProps> = ({
  slide,
  slideIndex,
  onContentUpdate,
  currentColors,
}) => {
  const renderSlideByType = () => {
    const title = slide.content?.title || "";
    const description = slide.content?.body || "";
    const images = slide.images || [];
    const imagePrompts: string[] = [];

    switch (slide.layout_type) {
      case 1:
        return (
          <Type1Layout
            title={title}
            description={description}
            slideId={slide.id}
            images={images}
            slideIndex={slideIndex}
            imagePrompts={imagePrompts}
            properties={slide.properties}
            onContentUpdate={onContentUpdate}
            currentColors={currentColors}
          />
        );

      case 2:
        // TODO: 实现 Type2Layout - 标题+项目列表
        return (
          <div className="slide-container w-full rounded-sm max-w-[1280px] shadow-lg p-20 max-h-[720px] flex items-center aspect-video bg-white relative z-20">
            <div className="text-center w-full">
              <h1 className="text-4xl font-bold mb-8">{title}</h1>
              <p className="text-lg text-gray-600">Type 2 布局 - 开发中</p>
            </div>
          </div>
        );

      case 3:
        // TODO: 实现 Type3Layout - 标题+项目列表+图片
        return (
          <div className="slide-container w-full rounded-sm max-w-[1280px] shadow-lg p-20 max-h-[720px] flex items-center aspect-video bg-white relative z-20">
            <div className="text-center w-full">
              <h1 className="text-4xl font-bold mb-8">{title}</h1>
              <p className="text-lg text-gray-600">Type 3 布局 - 开发中</p>
            </div>
          </div>
        );

      case 4:
        // TODO: 实现 Type4Layout - 标题+项目列表+多图片
        return (
          <div className="slide-container w-full rounded-sm max-w-[1280px] shadow-lg p-20 max-h-[720px] flex items-center aspect-video bg-white relative z-20">
            <div className="text-center w-full">
              <h1 className="text-4xl font-bold mb-8">{title}</h1>
              <p className="text-lg text-gray-600">Type 4 布局 - 开发中</p>
            </div>
          </div>
        );

      case 5:
        // TODO: 实现 Type5Layout - 标题+描述+图表
        return (
          <div className="slide-container w-full rounded-sm max-w-[1280px] shadow-lg p-20 max-h-[720px] flex items-center aspect-video bg-white relative z-20">
            <div className="text-center w-full">
              <h1 className="text-4xl font-bold mb-8">{title}</h1>
              <p className="text-lg text-gray-600">Type 5 布局 - 开发中</p>
            </div>
          </div>
        );

      default:
        return (
          <div className="slide-container w-full rounded-sm max-w-[1280px] shadow-lg p-20 max-h-[720px] flex items-center aspect-video bg-white relative z-20">
            <div className="text-center w-full">
              <h1 className="text-4xl font-bold mb-8">未知布局类型</h1>
              <p className="text-lg text-gray-600">
                布局类型 {slide.layout_type} 尚未实现
              </p>
            </div>
          </div>
        );
    }
  };

  return (
    <div className="slide-content-container flex-1 flex items-center justify-center bg-gray-100 p-8">
      {renderSlideByType()}
    </div>
  );
};

export default SlideContent;
