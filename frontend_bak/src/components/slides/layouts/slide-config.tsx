import { Slide } from "../../../types/slide";
import Type1Layout from "./Type1Layout";
import Type2Layout from "./Type2Layout";
import Type4Layout from "./Type4Layout";

// 渲染幻灯片内容的主函数
export const renderSlideContent = (
  slide: Slide,
  language: string = "English"
) => {
  switch (slide.type) {
    case 1:
      return (
        <Type1Layout
          slideIndex={slide.index}
          title={slide.content.title}
          slideId={slide.id}
          description={
            typeof slide.content.body === "string"
              ? slide.content.body
              : slide.content.body[0]?.description || ""
          }
          images={slide.images || []}
          image_prompts={slide.content.image_prompts || []}
        />
      );
    case 2:
      return (
        <Type2Layout
          title={slide.content.title}
          slideId={slide.id}
          slideIndex={slide.index}
          body={Array.isArray(slide.content.body) ? slide.content.body : []}
          language={language}
          design_index={slide.design_index || 2}
        />
      );
    case 4:
      return (
        <Type4Layout
          title={slide.content.title}
          slideId={slide.id}
          slideIndex={slide.index}
          images={slide.images || []}
          body={Array.isArray(slide.content.body) ? slide.content.body : []}
          image_prompts={slide.content.image_prompts || []}
        />
      );
    default:
      return (
        <div className="flex items-center justify-center h-96 bg-gray-100 rounded-lg">
          <div className="text-center">
            <p className="text-gray-500 mb-2">
              幻灯片类型 {slide.type} 正在开发中...
            </p>
            <div className="text-sm text-gray-400 space-y-1">
              <div>标题: {slide.content.title}</div>
              <div>
                内容:{" "}
                {typeof slide.content.body === "string"
                  ? slide.content.body
                  : "复杂内容"}
              </div>
            </div>
          </div>
        </div>
      );
  }
};
