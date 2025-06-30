"use client";

import React from "react";
import EditableText from "../../editor/EditableText";
import TypewriterText from "../../ui/TypewriterText";
import ImageEditor from "../elements/ImageEditor";

interface Type1LayoutProps {
  title: string;
  description: string;
  slideId: string;
  images: string[];
  slideIndex: number;
  imagePrompts?: string[];
  properties?: {
    design_index?: number;
    image_position?: string;
  } | null;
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

const Type1Layout: React.FC<Type1LayoutProps> = ({
  title,
  description,
  images,
  slideId,
  slideIndex,
  imagePrompts,
  properties,
  onContentUpdate,
  currentColors,
  isGenerating = false,
  isCurrentSlide = false,
}) => {
  const handleTitleUpdate = (content: string) => {
    if (onContentUpdate) {
      onContentUpdate("title", content);
    }
  };

  const handleDescriptionUpdate = (content: string) => {
    if (onContentUpdate) {
      onContentUpdate("body", content);
    }
  };

  const imagePosition = properties?.image_position || "right";
  const isImageLeft = imagePosition === "left";

  // 生成模式下的文本显示组件
  const GeneratingText: React.FC<{
    text: string;
    type: "title" | "description";
    className: string;
  }> = ({ text, type, className }) => {
    if (isGenerating && isCurrentSlide) {
      return (
        <TypewriterText
          text={text}
          speed={type === "title" ? 80 : 50}
          className={className}
          showCursor={true}
          isActive={true}
        />
      );
    }
    return <span className={className}>{text}</span>;
  };

  return (
    <div
      className="slide-container w-full rounded-sm max-w-[1280px] shadow-lg px-3 sm:px-12 lg:px-20 py-[10px] sm:py-[40px] lg:py-[86px] max-h-[720px] flex items-center aspect-video bg-white relative z-20"
      data-slide-element="true"
      data-slide-id={slideId}
      data-slide-index={slideIndex}
      data-slide-type="1"
      data-element-type="slide-container"
      data-element-id={`slide-${slideIndex}-container`}
      style={{
        fontFamily: currentColors?.fontFamily || "Inter, sans-serif",
      }}
    >
      <div
        className={`grid grid-cols-1 lg:grid-cols-2 gap-3 sm:gap-8 md:gap-12 lg:gap-16 w-full ${
          isImageLeft ? "lg:grid-flow-col-dense" : ""
        }`}
      >
        {/* 文本内容区域 */}
        <div
          className={`flex flex-col w-full items-start justify-center space-y-1 md:space-y-2 lg:space-y-6 ${
            isImageLeft ? "lg:col-start-2" : ""
          }`}
        >
          {/* 标题 */}
          <div className="w-full">
            {isGenerating ? (
              <h1 className="slide-title text-xl sm:text-2xl lg:text-[40px] leading-[36px] lg:leading-[48px] font-bold text-gray-900">
                <GeneratingText text={title || ""} type="title" className="" />
              </h1>
            ) : (
              <EditableText
                slideIndex={slideIndex}
                elementId={`slide-${slideIndex}-title`}
                type="title"
                content={title}
                onUpdate={handleTitleUpdate}
              />
            )}
          </div>

          {/* 描述内容 */}
          <div className="w-full">
            {isGenerating ? (
              <div className="slide-description text-sm sm:text-base lg:text-[20px] leading-[20px] lg:leading-[30px] font-normal text-gray-800">
                <GeneratingText
                  text={description || ""}
                  type="description"
                  className=""
                />
              </div>
            ) : (
              <EditableText
                slideIndex={slideIndex}
                elementId={`slide-${slideIndex}-description-body`}
                type="description-body"
                content={description}
                onUpdate={handleDescriptionUpdate}
              />
            )}
          </div>
        </div>

        {/* 图片区域 */}
        <div className={`${isImageLeft ? "lg:col-start-1" : ""}`}>
          {isGenerating ? (
            <div className="w-full aspect-video bg-gray-100 rounded-lg flex items-center justify-center">
              {images[0] ? (
                <img
                  src={images[0]}
                  alt={title}
                  className="w-full h-full object-cover rounded-lg"
                  onLoad={() => console.log("图片加载完成")}
                  onError={() => console.log("图片加载失败")}
                />
              ) : (
                <div className="text-gray-400 text-center">
                  <div className="text-4xl mb-2">🎨</div>
                  <p>正在生成图片...</p>
                </div>
              )}
            </div>
          ) : (
            <ImageEditor
              elementId={`slide-${slideIndex}-image`}
              slideIndex={slideIndex}
              initialImage={images[0]}
              title={title}
              promptContent={imagePrompts?.[0]}
              properties={properties}
              onImageUpdate={(imageUrl) => {
                if (onContentUpdate) {
                  onContentUpdate("images", [imageUrl]);
                }
              }}
            />
          )}
        </div>
      </div>

      {/* 生成状态指示器 */}
      {isGenerating && isCurrentSlide && (
        <div className="absolute top-4 right-4 flex items-center gap-2 bg-blue-100 text-blue-700 px-3 py-1 rounded-full text-sm">
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
          正在生成...
        </div>
      )}
    </div>
  );
};

export default Type1Layout;
