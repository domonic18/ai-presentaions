import { FileText, Layout } from "lucide-react";
import React from "react";
import { BASE_STYLES } from "../../lib/constants/styles";

interface LocalOutlineItem {
  index: number;
  title: string;
  description: string;
  layout_type: string;
}

interface OutlineDisplayProps {
  outline: LocalOutlineItem[];
}

const OutlineDisplay: React.FC<OutlineDisplayProps> = ({ outline }) => {
  const getLayoutIcon = (layoutType: string) => {
    switch (layoutType) {
      case "type_title":
        return <FileText className="w-5 h-5 text-blue-500" />;
      case "type_content":
        return <Layout className="w-5 h-5 text-green-500" />;
      default:
        return <Layout className="w-5 h-5 text-gray-500" />;
    }
  };

  if (outline.length === 0) {
    return null;
  }

  return (
    <div className="space-y-4">
      <h3 className={`${BASE_STYLES.TEXT.HEADING} text-lg mb-4`}>
        生成的演示大纲
      </h3>

      <div className="space-y-3">
        {outline.map((item) => (
          <div
            key={item.index}
            className={`${BASE_STYLES.CARD} p-4 hover:shadow-md transition-shadow duration-200`}
          >
            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 mt-1">
                {getLayoutIcon(item.layout_type)}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center space-x-2 mb-2">
                  <span className="inline-flex items-center justify-center w-6 h-6 bg-blue-100 text-blue-600 text-sm font-medium rounded-full">
                    {item.index}
                  </span>
                  <h4 className={`${BASE_STYLES.TEXT.HEADING} text-base`}>
                    {item.title}
                  </h4>
                </div>
                <p
                  className={`${BASE_STYLES.TEXT.MUTED} text-sm leading-relaxed`}
                >
                  {item.description}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
        <p className="text-blue-700 text-sm">
          <span className="font-medium">提示：</span>
          大纲已生成完成，您可以继续下一步选择主题，或点击&ldquo;重新生成大纲&rdquo;来调整内容。
        </p>
      </div>
    </div>
  );
};

export default OutlineDisplay;
