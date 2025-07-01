"use client";

import React from "react";
import { SlideProperties } from "../../types/slide";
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
  properties?: SlideProperties;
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
  isGenerating?: boolean;
  isCurrentSlide?: boolean;
}

const SlideContent: React.FC<SlideContentProps> = ({
  slide,
  slideIndex,
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  onContentUpdate,
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  currentColors,
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  isGenerating = false,
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  isCurrentSlide = false,
}) => {
  const renderSlideByType = () => {
    const title = slide.content?.title || "";
    const description = slide.content?.body || "";
    const images = slide.images || [];
    const imagePrompts: string[] = [];

    // 通用的幻灯片容器样式
    const slideContainerClass =
      "slide-container w-full rounded-sm max-w-[1280px] shadow-lg px-3 sm:px-12 lg:px-20 py-[10px] sm:py-[40px] lg:py-[86px] max-h-[720px] flex items-center aspect-video bg-white relative z-20";

    switch (slide.layout_type) {
      case 1:
        return (
          <Type1Layout
            title={title}
            description={description}
            slideId={slide.id}
            images={images}
            slideIndex={slideIndex}
            image_prompts={imagePrompts}
            properties={slide.properties}
          />
        );

      case 2:
        // 标题+项目列表
        return (
          <div className={slideContainerClass}>
            <div className="w-full">
              <h1 className="text-4xl font-bold mb-8 text-gray-900">
                {title || "标题"}
              </h1>
              <div className="text-lg text-gray-600 space-y-4">
                {description ? (
                  description
                    .split("\n")
                    .map((line, index) => <p key={index}>{line}</p>)
                ) : (
                  <p>Type 2 布局 - 开发中</p>
                )}
              </div>
            </div>
          </div>
        );

      case 3:
        // 标题+项目列表+图片
        return (
          <div className={slideContainerClass}>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 w-full">
              <div>
                <h1 className="text-4xl font-bold mb-8 text-gray-900">
                  {title || "标题"}
                </h1>
                <div className="text-lg text-gray-600 space-y-4">
                  {description ? (
                    description
                      .split("\n")
                      .map((line, index) => <p key={index}>{line}</p>)
                  ) : (
                    <p>Type 3 布局 - 开发中</p>
                  )}
                </div>
              </div>
              <div className="bg-gray-100 rounded-lg flex items-center justify-center">
                {images[0] ? (
                  <img
                    src={images[0]}
                    alt={title}
                    className="w-full h-full object-cover rounded-lg"
                  />
                ) : (
                  <div className="text-gray-400">🖼️ 图片区域</div>
                )}
              </div>
            </div>
          </div>
        );

      case 4:
        // 标题+项目列表+多图片
        return (
          <div className={slideContainerClass}>
            <div className="w-full">
              <h1 className="text-4xl font-bold mb-8 text-gray-900 text-center">
                {title || "标题"}
              </h1>
              <div className="text-lg text-gray-600 space-y-4 mb-8">
                {description ? (
                  description
                    .split("\n")
                    .map((line, index) => <p key={index}>{line}</p>)
                ) : (
                  <p>Type 4 布局 - 开发中</p>
                )}
              </div>
              <div className="grid grid-cols-2 gap-4">
                {images.map((image, index) => (
                  <div
                    key={index}
                    className="bg-gray-100 rounded-lg aspect-video flex items-center justify-center"
                  >
                    {image ? (
                      <img
                        src={image}
                        alt={`${title} ${index + 1}`}
                        className="w-full h-full object-cover rounded-lg"
                      />
                    ) : (
                      <div className="text-gray-400">🖼️</div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        );

      case 5:
        // 标题+描述+图表
        return (
          <div className={slideContainerClass}>
            <div className="w-full">
              <h1 className="text-4xl font-bold mb-8 text-gray-900 text-center">
                {title || "标题"}
              </h1>
              <div className="text-lg text-gray-600 space-y-4">
                {description ? (
                  description
                    .split("\n")
                    .map((line, index) => <p key={index}>{line}</p>)
                ) : (
                  <p>Type 5 布局 - 开发中</p>
                )}
              </div>
            </div>
          </div>
        );

      case 6:
        // 纯文本布局
        return (
          <div className={slideContainerClass}>
            <div className="text-center w-full">
              <h1 className="text-4xl font-bold mb-8 text-gray-900">
                {title || "标题"}
              </h1>
              <div className="text-lg text-gray-600 space-y-4">
                {description ? (
                  description
                    .split("\n")
                    .map((line, index) => <p key={index}>{line}</p>)
                ) : (
                  <p>正在生成内容...</p>
                )}
              </div>
            </div>
          </div>
        );

      default:
        return (
          <div className={slideContainerClass}>
            <div className="text-center w-full">
              <h1 className="text-4xl font-bold mb-8 text-gray-900">
                未知布局类型
              </h1>
              <p className="text-lg text-gray-600">
                布局类型 {slide.layout_type} 尚未实现
              </p>
            </div>
          </div>
        );
    }
  };

  return (
    <div className="slide-content-container flex-1 flex items-center justify-center bg-gray-100 min-h-0">
      <div className="w-full h-full flex items-center justify-center p-4">
        {renderSlideByType()}
      </div>
    </div>
  );
};

export default SlideContent;
