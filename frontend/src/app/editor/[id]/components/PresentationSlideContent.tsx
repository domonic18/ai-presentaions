import { Loader2, PlusIcon, Trash2, WandSparkles } from "lucide-react";
import React, { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { renderSlideContent } from "../../../../components/slides/layouts/slide-config";
import { addSlide } from "../../../../store/slices/presentationSlice";
import { RootState } from "../../../../store/store";
import { Slide } from "../../../../types/slide";

interface PresentationSlideContentProps {
  slide: Slide;
  index: number;
  presentationId: string;
  onDeleteSlide: (index: number) => void;
}

const PresentationSlideContent: React.FC<PresentationSlideContentProps> = ({
  slide,
  index,
  presentationId,
  onDeleteSlide,
}) => {
  const dispatch = useDispatch();
  const [isUpdating, setIsUpdating] = useState(false);
  const [showNewSlideSelection, setShowNewSlideSelection] = useState(false);

  const { presentationData, isStreaming } = useSelector(
    (state: RootState) => state.presentation
  );

  const handleSubmit = async () => {
    // 处理幻灯片更新逻辑
    console.log("Update slide:", slide.index);
    setIsUpdating(true);

    // 模拟API调用
    setTimeout(() => {
      setIsUpdating(false);
    }, 1000);
  };

  const handleNewSlide = (type: number) => {
    console.log(`Adding new slide of type ${type} after slide ${index}`);
    const newSlide: Slide = {
      id: `slide-${Date.now()}`,
      index: index + 1,
      type: type,
      content: {
        title: "新幻灯片标题",
        body: "新幻灯片内容",
      },
      presentation_id: presentationId,
    };

    dispatch(addSlide({ slide: newSlide, index: index + 1 }));
    setShowNewSlideSelection(false);
  };

  // 当数据更新时滚动到新幻灯片
  useEffect(() => {
    if (
      presentationData &&
      presentationData?.slides &&
      presentationData.slides.length > 1 &&
      isStreaming
    ) {
      const slideElement = document.getElementById(`slide-${index}`);
      if (slideElement) {
        slideElement.scrollIntoView({
          behavior: "smooth",
          block: "center",
        });
      }
    }
  }, [presentationData?.slides, isStreaming, index]);

  const language = presentationData?.presentation?.language || "Chinese";

  return (
    <>
      <div
        id={`slide-${isStreaming ? index : slide.index}`}
        className="w-full max-w-[1280px] flex items-center max-md:mb-4 justify-center relative"
      >
        {isStreaming && (
          <Loader2 className="w-8 h-8 absolute right-2 top-2 z-30 text-blue-800 animate-spin" />
        )}

        <div className="w-full group">
          {/* 渲染幻灯片内容 */}
          {renderSlideContent(slide, language)}

          {/* 添加新幻灯片按钮 */}
          {!showNewSlideSelection && (
            <div className="group-hover:opacity-100 hidden md:block opacity-0 transition-opacity my-4 duration-300">
              {!isStreaming && (
                <div
                  onClick={() => setShowNewSlideSelection(true)}
                  className="bg-white shadow-md w-[80px] py-2 border hover:border-blue-500 duration-300 flex items-center justify-center rounded-lg cursor-pointer mx-auto"
                >
                  <PlusIcon className="text-gray-500 text-base cursor-pointer" />
                </div>
              )}
            </div>
          )}

          {/* 新幻灯片类型选择 */}
          {showNewSlideSelection && (
            <div className="my-4 p-4 bg-white rounded-lg shadow-lg border">
              <h3 className="text-lg font-semibold mb-4">选择幻灯片类型</h3>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {[
                  { type: 1, name: "标题+图片", desc: "标题和描述配图片" },
                  { type: 2, name: "列表", desc: "项目列表展示" },
                  { type: 4, name: "图文混排", desc: "文字和图片组合" },
                  { type: 5, name: "图表", desc: "数据图表展示" },
                  { type: 6, name: "纯文本", desc: "纯文本内容" },
                  { type: 7, name: "图标列表", desc: "带图标的列表" },
                ].map((layoutType) => (
                  <button
                    key={layoutType.type}
                    onClick={() => handleNewSlide(layoutType.type)}
                    className="p-3 border border-gray-200 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors text-left"
                  >
                    <div className="font-medium text-sm">{layoutType.name}</div>
                    <div className="text-xs text-gray-500 mt-1">
                      {layoutType.desc}
                    </div>
                  </button>
                ))}
              </div>
              <div className="flex justify-end mt-4">
                <button
                  onClick={() => setShowNewSlideSelection(false)}
                  className="px-4 py-2 text-gray-600 hover:text-gray-800 transition-colors"
                >
                  取消
                </button>
              </div>
            </div>
          )}

          {/* 删除按钮 */}
          {!isStreaming && (
            <div
              onClick={() => onDeleteSlide(slide.index)}
              className="absolute top-2 z-20 sm:top-4 right-2 sm:right-4 hidden md:block transition-transform hover:scale-110 cursor-pointer"
              title="删除幻灯片"
            >
              <div className="p-2 bg-red-500 hover:bg-red-600 text-white rounded-lg shadow-md">
                <Trash2 className="w-4 h-4" />
              </div>
            </div>
          )}

          {/* 编辑按钮 */}
          {!isStreaming && (
            <div className="absolute top-2 z-20 sm:top-4 left-2 sm:left-4 hidden md:block transition-transform hover:scale-110">
              <div
                onClick={handleSubmit}
                className="p-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg shadow-md cursor-pointer"
                title="编辑幻灯片"
              >
                {isUpdating ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <WandSparkles className="w-4 h-4" />
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  );
};

export default PresentationSlideContent;
