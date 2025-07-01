"use client";

import React, { useState } from "react";
import { SlideProperties } from "../../../types/slide";

interface ImageEditorProps {
  elementId: string;
  slideIndex: number;
  initialImage?: string;
  title: string;
  promptContent?: string;
  properties?: SlideProperties | null;
  onImageUpdate?: (imageUrl: string) => void;
}

const ImageEditor: React.FC<ImageEditorProps> = ({
  elementId,
  initialImage,
  title,
  promptContent,
  onImageUpdate,
}) => {
  const [imageUrl, setImageUrl] = useState(initialImage || "");
  const [isLoading, setIsLoading] = useState(false);

  const handleImageChange = (newImageUrl: string) => {
    setImageUrl(newImageUrl);
    if (onImageUpdate) {
      onImageUpdate(newImageUrl);
    }
  };

  const handleImageUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setIsLoading(true);
      const reader = new FileReader();
      reader.onload = (e) => {
        const result = e.target?.result as string;
        handleImageChange(result);
        setIsLoading(false);
      };
      reader.readAsDataURL(file);
    }
  };

  return (
    <div
      className="w-full aspect-video bg-gray-100 rounded-lg overflow-hidden relative group"
      data-element-id={elementId}
      data-element-type="image-editor"
    >
      {isLoading ? (
        <div className="w-full h-full flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500 mx-auto mb-2"></div>
            <p className="text-gray-500 text-sm">加载中...</p>
          </div>
        </div>
      ) : imageUrl ? (
        <div className="relative w-full h-full">
          <img
            src={imageUrl}
            alt={title}
            className="w-full h-full object-cover"
            onError={() => {
              setImageUrl("");
            }}
          />
          <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-20 transition-all duration-200 flex items-center justify-center">
            <label className="opacity-0 group-hover:opacity-100 transition-opacity duration-200 bg-white bg-opacity-90 px-4 py-2 rounded-lg cursor-pointer hover:bg-opacity-100">
              <span className="text-sm font-medium text-gray-700">
                更换图片
              </span>
              <input
                type="file"
                accept="image/*"
                onChange={handleImageUpload}
                className="hidden"
              />
            </label>
          </div>
        </div>
      ) : (
        <div className="w-full h-full flex items-center justify-center">
          <div className="text-center">
            <div className="text-4xl mb-4 text-gray-400">🖼️</div>
            <p className="text-gray-500 mb-4">
              {promptContent || "点击添加图片"}
            </p>
            <label className="inline-block bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded-lg cursor-pointer transition-colors">
              <span className="text-sm font-medium">选择图片</span>
              <input
                type="file"
                accept="image/*"
                onChange={handleImageUpload}
                className="hidden"
              />
            </label>
          </div>
        </div>
      )}
    </div>
  );
};

export default ImageEditor;
