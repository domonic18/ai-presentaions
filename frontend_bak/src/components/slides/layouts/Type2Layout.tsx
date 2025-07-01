import React from "react";
import { useSelector } from "react-redux";
import { RootState } from "../../../store/store";
import { SlideBodyItem } from "../../../types/slide";

interface Type2LayoutProps {
  title: string;
  slideId: string;
  slideIndex: number;
  body: SlideBodyItem[];
  language?: string;
  design_index?: number;
}

const Type2Layout: React.FC<Type2LayoutProps> = ({
  title,
  slideId,
  slideIndex,
  body,
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  language = "English",
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  design_index = 2,
}) => {
  const { currentColors } = useSelector((state: RootState) => state.theme);

  return (
    <div
      className="slide-container w-full rounded-sm max-w-[1280px] shadow-lg px-3 sm:px-12 lg:px-20 py-[10px] sm:py-[40px] lg:py-[86px] max-h-[720px] aspect-video bg-white relative z-20"
      data-slide-element
      data-slide-id={slideId}
      data-slide-index={slideIndex}
      data-slide-type="2"
      data-element-type="slide-container"
      data-element-id={`slide-${slideIndex}-container`}
      style={{
        fontFamily: "Inter, sans-serif",
        backgroundColor: currentColors.surface,
        color: currentColors.text,
      }}
    >
      <div className="flex flex-col space-y-6 w-full h-full">
        {/* 标题 */}
        <h1 className="text-xl sm:text-2xl lg:text-[40px] leading-[36px] lg:leading-[48px] font-bold slide-title text-center">
          {title || "输入标题"}
        </h1>

        {/* 内容列表 */}
        <div className="flex-1 space-y-4 overflow-y-auto">
          {body.length > 0 ? (
            body.map((item, index) => (
              <div key={index} className="space-y-2">
                <h3 className="text-lg sm:text-xl font-semibold text-gray-800">
                  {item.title}
                </h3>
                <p className="text-sm sm:text-base text-gray-600 leading-relaxed">
                  {item.description}
                </p>
                {item.bullets && item.bullets.length > 0 && (
                  <ul className="list-disc list-inside space-y-1 ml-4">
                    {item.bullets.map((bullet, bulletIndex) => (
                      <li key={bulletIndex} className="text-sm text-gray-600">
                        {bullet}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            ))
          ) : (
            <div className="flex items-center justify-center h-full text-gray-400">
              <p>点击添加内容项目</p>
            </div>
          )}
        </div>
      </div>

      {/* 页脚 */}
      <div
        className="absolute bottom-4 right-4 text-xs opacity-30"
        style={{ color: currentColors.textSecondary }}
      >
        Powered by AI
      </div>
    </div>
  );
};

export default Type2Layout;
