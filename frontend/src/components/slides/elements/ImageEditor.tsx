"use client";

import { Upload, Wand2, X } from "lucide-react";
import React, { useRef, useState } from "react";
import Button from "../../ui/Button";

interface ImageEditorProps {
  elementId: string;
  slideIndex: number;
  initialImage?: string;
  title: string;
  promptContent?: string;
  properties?: {
    design_index?: number;
    image_position?: string;
  } | null;
  onImageUpdate?: (imageUrl: string) => void;
}

const ImageEditor: React.FC<ImageEditorProps> = ({
  elementId,
  slideIndex,
  initialImage,
  title,
  promptContent,
  onImageUpdate,
}) => {
  const [currentImage, setCurrentImage] = useState<string>(initialImage || "");
  const [isUploading, setIsUploading] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [showUploadOptions, setShowUploadOptions] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileUpload = async (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    try {
      // TODO: 实现文件上传逻辑
      const imageUrl = URL.createObjectURL(file);
      setCurrentImage(imageUrl);
      if (onImageUpdate) {
        onImageUpdate(imageUrl);
      }
    } catch (error) {
      console.error("上传图片失败:", error);
    } finally {
      setIsUploading(false);
    }
  };

  const handleAIGenerate = async () => {
    if (!promptContent) return;

    setIsGenerating(true);
    try {
      // TODO: 实现AI生成图片逻辑
      console.log("生成图片:", promptContent);
      // 模拟生成结果
      await new Promise((resolve) => setTimeout(resolve, 2000));
      const generatedImageUrl =
        "https://via.placeholder.com/400x300?text=AI+Generated";
      setCurrentImage(generatedImageUrl);
      if (onImageUpdate) {
        onImageUpdate(generatedImageUrl);
      }
    } catch (error) {
      console.error("生成图片失败:", error);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleRemoveImage = () => {
    setCurrentImage("");
    if (onImageUpdate) {
      onImageUpdate("");
    }
  };

  return (
    <div
      className="relative group w-full h-[200px] md:h-[250px] lg:h-[300px] overflow-hidden rounded-lg border-2 border-gray-200 bg-gray-50 hover:border-blue-300 transition-all duration-200"
      data-element-type="image"
      data-slide-index={slideIndex}
      data-element-id={elementId}
    >
      {currentImage ? (
        <>
          <img
            src={currentImage}
            alt={title}
            className="w-full h-full object-cover"
          />
          {/* 图片操作按钮 */}
          <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
            <div className="flex space-x-2">
              <Button
                size="sm"
                onClick={handleRemoveImage}
                className="bg-red-500 text-white hover:bg-red-600"
              >
                <X className="w-4 h-4" />
              </Button>
              <Button
                size="sm"
                onClick={() => fileInputRef.current?.click()}
                disabled={isUploading}
                className="bg-blue-500 text-white hover:bg-blue-600"
              >
                <Upload className="w-4 h-4" />
              </Button>
              {promptContent && (
                <Button
                  size="sm"
                  onClick={handleAIGenerate}
                  disabled={isGenerating}
                  className="bg-purple-500 text-white hover:bg-purple-600"
                >
                  <Wand2 className="w-4 h-4" />
                </Button>
              )}
            </div>
          </div>
        </>
      ) : (
        <div className="flex flex-col items-center justify-center h-full space-y-4">
          <div className="text-gray-400 text-sm text-center">
            点击上传图片或使用AI生成
          </div>
          <div className="flex space-x-2">
            <Button
              onClick={() => fileInputRef.current?.click()}
              disabled={isUploading}
              className="bg-blue-500 text-white hover:bg-blue-600"
            >
              <Upload className="w-4 h-4 mr-2" />
              {isUploading ? "上传中..." : "上传图片"}
            </Button>
            {promptContent && (
              <Button
                onClick={handleAIGenerate}
                disabled={isGenerating}
                className="bg-purple-500 text-white hover:bg-purple-600"
              >
                <Wand2 className="w-4 h-4 mr-2" />
                {isGenerating ? "生成中..." : "AI生成"}
              </Button>
            )}
          </div>
        </div>
      )}

      {/* 隐藏的文件输入 */}
      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        onChange={handleFileUpload}
        className="hidden"
      />

      {/* 上传选项弹窗 */}
      {showUploadOptions && (
        <div className="absolute inset-0 bg-black bg-opacity-50 flex items-center justify-center z-10">
          <div className="bg-white rounded-lg p-6 max-w-sm w-full mx-4">
            <h3 className="text-lg font-semibold mb-4">选择图片来源</h3>
            <div className="space-y-3">
              <Button
                onClick={() => {
                  fileInputRef.current?.click();
                  setShowUploadOptions(false);
                }}
                disabled={isUploading}
                className="w-full justify-start"
              >
                <Upload className="w-4 h-4 mr-2" />
                {isUploading ? "上传中..." : "上传新图片"}
              </Button>
              {promptContent && (
                <Button
                  onClick={() => {
                    handleAIGenerate();
                    setShowUploadOptions(false);
                  }}
                  disabled={isGenerating}
                  className="w-full justify-start"
                >
                  <Wand2 className="w-4 h-4 mr-2" />
                  {isGenerating ? "生成中..." : "AI生成图片"}
                </Button>
              )}
              <Button
                onClick={() => setShowUploadOptions(false)}
                variant="secondary"
                className="w-full"
              >
                取消
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ImageEditor;
