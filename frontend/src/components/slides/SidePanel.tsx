"use client";

import { Grid3X3, LayoutList, Plus, Trash2, X } from "lucide-react";
import React, { useEffect, useState } from "react";
import Button from "../ui/Button";
import Type1Mini from "./thumbnails/Type1Mini";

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
}

interface SidePanelProps {
  slides: SlideData[];
  selectedSlide: number;
  onSlideClick: (index: number) => void;
  onAddSlide: () => void;
  onDeleteSlide: (slideId: string, slideIndex: number) => void;
  isMobilePanelOpen?: boolean;
  setIsMobilePanelOpen?: (value: boolean) => void;
  loading?: boolean;
  isGenerating?: boolean;
  currentGeneratingSlide?: number;
}

const SidePanel: React.FC<SidePanelProps> = ({
  slides,
  selectedSlide,
  onSlideClick,
  onAddSlide,
  onDeleteSlide,
  isMobilePanelOpen = false,
  setIsMobilePanelOpen,
  loading = false,
  isGenerating = false,
  currentGeneratingSlide = -1,
}) => {
  const [isOpen, setIsOpen] = useState(true);
  const [viewMode, setViewMode] = useState<"list" | "grid">("grid");

  useEffect(() => {
    if (window.innerWidth < 768) {
      setIsOpen(isMobilePanelOpen);
    }
  }, [isMobilePanelOpen]);

  const handleClose = () => {
    setIsOpen(false);
    if (window.innerWidth < 768 && setIsMobilePanelOpen) {
      setIsMobilePanelOpen(false);
    }
  };

  const renderSlideContent = (slide: SlideData, index: number) => {
    const title = slide.content?.title || `幻灯片 ${index + 1}`;
    const description = slide.content?.body || "";
    const image = slide.images?.[0] || "";

    // 判断当前幻灯片是否正在生成
    const isCurrentlyGenerating =
      isGenerating && index === currentGeneratingSlide;

    // 根据幻灯片类型渲染不同的缩略图
    switch (slide.layout_type) {
      case 1:
      default:
        return (
          <Type1Mini
            title={title}
            description={description}
            image={image}
            isSelected={selectedSlide === index}
            onClick={() => onSlideClick(index)}
            isGenerating={isCurrentlyGenerating}
          />
        );
    }
  };

  // 加载状态
  if (loading || !slides || slides.length === 0) {
    return (
      <div className="w-80 bg-gray-50 border-r border-gray-200 p-4">
        <div className="space-y-4">
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 rounded-lg animate-pulse bg-gray-200" />
            <div className="w-full h-2 rounded-lg animate-pulse bg-gray-200" />
          </div>
          {Array.from({ length: 8 }).map((_, index) => (
            <div key={index} className="animate-pulse">
              <div className="w-full aspect-video bg-gray-200 rounded-lg" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (!isOpen) {
    return (
      <div className="hidden xl:block fixed left-4 top-1/2 -translate-y-1/2 z-50">
        <Button
          onClick={() => setIsOpen(true)}
          className="bg-white hover:bg-gray-50 shadow-lg"
        >
          <LayoutList className="text-black" size={20} />
        </Button>
      </div>
    );
  }

  return (
    <>
      {/* 桌面端侧边栏 */}
      <div className="hidden xl:flex w-80 bg-gray-50 border-r border-gray-200 flex-col">
        {/* 头部控制栏 */}
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">幻灯片</h2>
            <Button
              onClick={handleClose}
              size="sm"
              className="text-gray-500 hover:text-gray-700"
            >
              <X size={16} />
            </Button>
          </div>

          {/* 视图模式切换 */}
          <div className="flex items-center gap-2">
            <Button
              onClick={() => setViewMode("list")}
              size="sm"
              className={
                viewMode === "list"
                  ? "bg-blue-100 text-blue-600"
                  : "text-gray-600"
              }
            >
              <LayoutList size={16} />
            </Button>
            <Button
              onClick={() => setViewMode("grid")}
              size="sm"
              className={
                viewMode === "grid"
                  ? "bg-blue-100 text-blue-600"
                  : "text-gray-600"
              }
            >
              <Grid3X3 size={16} />
            </Button>
            <div className="flex-1" />
            <Button
              onClick={onAddSlide}
              size="sm"
              className="bg-blue-600 text-white hover:bg-blue-700"
            >
              <Plus size={16} />
            </Button>
          </div>
        </div>

        {/* 幻灯片列表 */}
        <div className="flex-1 overflow-y-auto p-4">
          <div className="space-y-3">
            {slides.map((slide, index) => (
              <div key={slide.id} className="relative group">
                {/* 幻灯片缩略图 */}
                {renderSlideContent(slide, index)}

                {/* 幻灯片信息 */}
                <div className="mt-2 flex items-center justify-between">
                  <div className="text-xs text-gray-600">第 {index + 1} 页</div>
                  {slides.length > 1 && (
                    <Button
                      onClick={() => onDeleteSlide(slide.id, index)}
                      size="sm"
                      className="text-red-500 hover:text-red-700 opacity-0 group-hover:opacity-100 transition-opacity"
                    >
                      <Trash2 size={12} />
                    </Button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 移动端侧边栏 */}
      {isMobilePanelOpen && (
        <div className="xl:hidden fixed inset-0 z-50 bg-black bg-opacity-50">
          <div className="w-80 bg-white h-full flex flex-col">
            {/* 移动端头部 */}
            <div className="p-4 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-gray-900">幻灯片</h2>
                <Button
                  onClick={handleClose}
                  size="sm"
                  className="text-gray-500 hover:text-gray-700"
                >
                  <X size={16} />
                </Button>
              </div>
            </div>

            {/* 移动端幻灯片列表 */}
            <div className="flex-1 overflow-y-auto p-4">
              <div className="space-y-3">
                {slides.map((slide, index) => (
                  <div key={slide.id} className="relative">
                    {renderSlideContent(slide, index)}
                    <div className="mt-2 text-xs text-gray-600 text-center">
                      第 {index + 1} 页
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 移动端打开按钮 */}
      {!isMobilePanelOpen && (
        <div className="xl:hidden fixed left-4 bottom-4 z-50">
          <Button
            onClick={() => setIsMobilePanelOpen?.(true)}
            className="bg-blue-600 text-white p-3 rounded-full shadow-lg"
          >
            <LayoutList size={20} />
          </Button>
        </div>
      )}
    </>
  );
};

export default SidePanel;
