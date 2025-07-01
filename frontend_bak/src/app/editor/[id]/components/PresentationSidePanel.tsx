import { LayoutList, ListTree, PanelRightOpen, X } from "lucide-react";
import React, { useEffect, useState } from "react";
import { useSelector } from "react-redux";
import Button from "../../../../components/ui/Button";
import { RootState } from "../../../../store/store";

interface PresentationSidePanelProps {
  selectedSlide: number;
  onSlideClick: (index: number) => void;
  loading: boolean;
  isMobilePanelOpen: boolean;
  setIsMobilePanelOpen: (value: boolean) => void;
}

const PresentationSidePanel: React.FC<PresentationSidePanelProps> = ({
  selectedSlide,
  onSlideClick,
  loading,
  isMobilePanelOpen,
  setIsMobilePanelOpen,
}) => {
  const [isOpen, setIsOpen] = useState(true);
  const [active, setActive] = useState<"list" | "grid">("grid");

  const { presentationData, isStreaming } = useSelector(
    (state: RootState) => state.presentation
  );
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const { currentTheme, currentColors } = useSelector(
    (state: RootState) => state.theme
  );

  useEffect(() => {
    if (window.innerWidth < 768) {
      setIsOpen(isMobilePanelOpen);
    }
  }, [isMobilePanelOpen]);

  const handleClose = () => {
    setIsOpen(false);
    if (window.innerWidth < 768) {
      setIsMobilePanelOpen(false);
    }
  };

  // Loading state
  if (
    !presentationData ||
    loading ||
    !presentationData?.slides ||
    presentationData?.slides.length === 0
  ) {
    return null;
  }

  return (
    <>
      {/* Desktop Toggle Button - Always visible when panel is closed */}
      {!isOpen && (
        <div className="hidden xl:block fixed left-4 top-1/2 -translate-y-1/2 z-50">
          <Button
            onClick={() => setIsOpen(true)}
            className="bg-white hover:bg-gray-50 shadow-lg"
          >
            <PanelRightOpen className="text-black" size={20} />
          </Button>
        </div>
      )}

      {/* Mobile Toggle Button */}
      {!isMobilePanelOpen && (
        <div className="xl:hidden fixed left-4 bottom-4 z-50">
          <Button
            onClick={() => setIsMobilePanelOpen(true)}
            className="bg-blue-600 text-white p-3 rounded-full shadow-lg"
          >
            <PanelRightOpen className="text-white" size={20} />
          </Button>
        </div>
      )}

      {/* Side Panel */}
      <div
        className={`
          fixed xl:relative inset-y-0 left-0 z-40 
          ${isOpen || isMobilePanelOpen ? "block" : "hidden xl:block"} 
          ${isOpen ? "w-72" : "w-0 xl:w-72"}
          bg-white border-r border-gray-200 shadow-lg xl:shadow-none
          transition-all duration-300 ease-in-out
        `}
        style={{ backgroundColor: currentColors.surface }}
      >
        <div className="flex flex-col h-full">
          {/* Header */}
          <div className="flex items-center justify-between p-4 border-b border-gray-200">
            <div className="flex items-center gap-2">
              <h3 className="text-sm font-semibold text-gray-700">幻灯片</h3>
              <span className="text-xs text-gray-500">
                ({presentationData.slides.length})
              </span>
            </div>
            <div className="flex items-center gap-2">
              {/* View Toggle */}
              <div className="flex items-center bg-gray-100 rounded-lg p-1">
                <button
                  onClick={() => setActive("grid")}
                  className={`p-1 rounded ${
                    active === "grid"
                      ? "bg-white shadow-sm text-blue-600"
                      : "text-gray-500 hover:text-gray-700"
                  }`}
                >
                  <LayoutList size={16} />
                </button>
                <button
                  onClick={() => setActive("list")}
                  className={`p-1 rounded ${
                    active === "list"
                      ? "bg-white shadow-sm text-blue-600"
                      : "text-gray-500 hover:text-gray-700"
                  }`}
                >
                  <ListTree size={16} />
                </button>
              </div>

              {/* Close Button */}
              <Button
                onClick={handleClose}
                size="sm"
                variant="outline"
                className="xl:hidden"
              >
                <X size={16} />
              </Button>
            </div>
          </div>

          {/* Slides List */}
          <div className="flex-1 overflow-y-auto p-2">
            <div
              className={
                active === "grid" ? "space-y-2" : "grid grid-cols-2 gap-2"
              }
            >
              {presentationData.slides.map((slide, index) => (
                <div
                  key={slide.id}
                  onClick={() => onSlideClick(index)}
                  className={`
                    relative cursor-pointer rounded-lg border-2 transition-all duration-200
                    ${
                      selectedSlide === index
                        ? "border-blue-500 bg-blue-50"
                        : "border-gray-200 hover:border-gray-300 hover:bg-gray-50"
                    }
                    ${
                      isStreaming && index === selectedSlide
                        ? "animate-pulse"
                        : ""
                    }
                  `}
                >
                  {/* Slide Thumbnail */}
                  <div className="aspect-video bg-white rounded-lg overflow-hidden">
                    <div
                      className="w-full h-full p-2 text-xs"
                      style={{
                        backgroundColor: currentColors.surface,
                        color: currentColors.text,
                      }}
                    >
                      {/* 简化的缩略图显示 */}
                      <div className="font-bold truncate mb-1">
                        {slide.content.title || `幻灯片 ${index + 1}`}
                      </div>
                      <div className="text-gray-500 text-xs line-clamp-2">
                        {typeof slide.content.body === "string"
                          ? slide.content.body
                          : Array.isArray(slide.content.body)
                          ? slide.content.body[0]?.title || ""
                          : ""}
                      </div>

                      {/* 类型指示器 */}
                      <div className="absolute bottom-1 right-1 bg-gray-600 text-white text-xs px-1 rounded">
                        T{slide.type}
                      </div>
                    </div>
                  </div>

                  {/* Slide Number */}
                  <div className="absolute top-1 left-1 bg-black bg-opacity-60 text-white text-xs px-1 rounded">
                    {index + 1}
                  </div>

                  {/* Streaming Indicator */}
                  {isStreaming && index === selectedSlide && (
                    <div className="absolute inset-0 bg-blue-500 bg-opacity-20 rounded-lg flex items-center justify-center">
                      <div className="w-4 h-4 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Mobile Overlay */}
      {isMobilePanelOpen && (
        <div
          className="xl:hidden fixed inset-0 bg-black bg-opacity-50 z-30"
          onClick={() => setIsMobilePanelOpen(false)}
        />
      )}
    </>
  );
};

export default PresentationSidePanel;
