"use client";

import { LayoutList, Plus, Trash2, X } from "lucide-react";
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
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 rounded-lg animate-pulse bg-gray-200" />
            <div className="w-full h-2 rounded-lg animate-pulse bg-gray-200" />
          </div>
          {Array.from({ length: 6 }).map((_, index) => (
            <div key={index} className="animate-pulse">
              <div className="w-full h-32 bg-gray-200 rounded-lg" />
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
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-900">幻灯片</h2>
            <div className="flex items-center gap-2">
              <Button
                onClick={onAddSlide}
                size="sm"
                className="bg-blue-600 text-white hover:bg-blue-700"
              >
                <Plus size={16} />
              </Button>
              <Button
                onClick={handleClose}
                size="sm"
                className="text-gray-500 hover:text-gray-700"
              >
                <X size={16} />
              </Button>
            </div>
          </div>
        </div>

        {/* 幻灯片列表 */}
        <div className="flex-1 overflow-y-auto p-3">
          <div className="space-y-2">
            {slides.map((slide, index) => (
              <div key={slide.id} className="relative group">
                {/* 幻灯片缩略图 - 缩小尺寸 */}
                <div className="transform scale-75 origin-top-left">
                  {renderSlideContent(slide, index)}
                </div>

                {/* 幻灯片信息 */}
                <div className="mt-1 flex items-center justify-between px-2">
                  <div className="text-xs text-gray-600 font-medium">
                    第 {index + 1} 页
                  </div>
                  {slides.length > 1 && (
                    <Button
                      onClick={() => onDeleteSlide(slide.id, index)}
                      size="sm"
                      className="text-red-500 hover:text-red-700 opacity-0 group-hover:opacity-100 transition-opacity p-1"
                    >
                      <Trash2 size={10} />
                    </Button>
                  )}
                </div>

                {/* 选中状态指示器 */}
                {selectedSlide === index && (
                  <div className="absolute -left-1 top-0 w-1 h-full bg-blue-500 rounded-r" />
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 移动端侧边栏 */}
      {isMobilePanelOpen && (
        <div className="xl:hidden fixed inset-0 z-50 flex">
          <div className="w-80 bg-white shadow-xl flex flex-col">
            {/* 头部控制栏 */}
            <div className="p-4 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-gray-900">幻灯片</h2>
                <div className="flex items-center gap-2">
                  <Button
                    onClick={onAddSlide}
                    size="sm"
                    className="bg-blue-600 text-white hover:bg-blue-700"
                  >
                    <Plus size={16} />
                  </Button>
                  <Button
                    onClick={() => setIsMobilePanelOpen?.(false)}
                    size="sm"
                    className="text-gray-500 hover:text-gray-700"
                  >
                    <X size={16} />
                  </Button>
                </div>
              </div>
            </div>

            {/* 幻灯片列表 */}
            <div className="flex-1 overflow-y-auto p-3">
              <div className="space-y-2">
                {slides.map((slide, index) => (
                  <div key={slide.id} className="relative group">
                    {/* 幻灯片缩略图 - 缩小尺寸 */}
                    <div className="transform scale-75 origin-top-left">
                      {renderSlideContent(slide, index)}
                    </div>

                    {/* 幻灯片信息 */}
                    <div className="mt-1 flex items-center justify-between px-2">
                      <div className="text-xs text-gray-600 font-medium">
                        第 {index + 1} 页
                      </div>
                      {slides.length > 1 && (
                        <Button
                          onClick={() => onDeleteSlide(slide.id, index)}
                          size="sm"
                          className="text-red-500 hover:text-red-700 opacity-0 group-hover:opacity-100 transition-opacity p-1"
                        >
                          <Trash2 size={10} />
                        </Button>
                      )}
                    </div>

                    {/* 选中状态指示器 */}
                    {selectedSlide === index && (
                      <div className="absolute -left-1 top-0 w-1 h-full bg-blue-500 rounded-r" />
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
          <div
            className="flex-1 bg-black bg-opacity-50"
            onClick={() => setIsMobilePanelOpen?.(false)}
          />
        </div>
      )}
    </>
  );
};

export default SidePanel;
