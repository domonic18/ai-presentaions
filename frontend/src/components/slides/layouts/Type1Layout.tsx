"use client";

import React from "react";
import EditableText from "../../editor/EditableText";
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
          <EditableText
            slideIndex={slideIndex}
            elementId={`slide-${slideIndex}-title`}
            type="title"
            content={title}
            onUpdate={handleTitleUpdate}
          />
          <EditableText
            slideIndex={slideIndex}
            elementId={`slide-${slideIndex}-description-body`}
            type="description-body"
            content={description}
            onUpdate={handleDescriptionUpdate}
          />
        </div>

        {/* 图片区域 */}
        <div className={`${isImageLeft ? "lg:col-start-1" : ""}`}>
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
        </div>
      </div>
    </div>
  );
};

export default Type1Layout;
