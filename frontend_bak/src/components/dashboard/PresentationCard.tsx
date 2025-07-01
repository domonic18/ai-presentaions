import { Edit, Eye, MoreVertical, Trash2 } from "lucide-react";
import React, { useState } from "react";
import { BASE_STYLES } from "../../lib/constants/styles";
import { Presentation } from "../../types";

interface PresentationCardProps {
  presentation: Presentation;
  onEdit: (id: string) => void;
  onView: (id: string) => void;
  onDelete: (id: string) => void;
}

const PresentationCard: React.FC<PresentationCardProps> = ({
  presentation,
  onEdit,
  onView,
  onDelete,
}) => {
  const [showDropdown, setShowDropdown] = useState(false);

  const handleDropdownToggle = (e: React.MouseEvent) => {
    e.stopPropagation();
    setShowDropdown(!showDropdown);
  };

  const handleMenuAction = (e: React.MouseEvent, action: () => void) => {
    e.stopPropagation();
    action();
    setShowDropdown(false);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("zh-CN", {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  };

  return (
    <div className="group bg-white rounded-lg shadow hover:shadow-md transition-shadow cursor-pointer">
      {/* 预览区域 */}
      <div className="aspect-w-16 aspect-h-9 bg-gray-100 rounded-t-lg overflow-hidden">
        <div
          className="w-full h-40 bg-gradient-to-br from-blue-100 to-blue-200 flex items-center justify-center group-hover:opacity-75 transition-opacity cursor-pointer"
          onClick={() => onEdit(presentation.id)}
        >
          <div className="text-center">
            <div className="w-12 h-12 bg-blue-500 rounded-lg flex items-center justify-center mx-auto mb-2">
              <span className="text-white font-bold text-lg">
                {presentation.title.charAt(0).toUpperCase()}
              </span>
            </div>
            <p className="text-blue-700 text-sm font-medium">
              {presentation.slide_count} 页
            </p>
          </div>
        </div>
      </div>

      {/* 卡片内容 */}
      <div className="p-4">
        <div className="flex items-start justify-between">
          <div className="flex-1 min-w-0">
            {/* 标题 */}
            <h3 className={`${BASE_STYLES.TEXT.HEADING} text-lg truncate`}>
              {presentation.title}
            </h3>

            {/* 描述 */}
            <p
              className={`${BASE_STYLES.TEXT.MUTED} text-sm mt-1 line-clamp-2`}
            >
              {presentation.description}
            </p>

            {/* 元信息 */}
            <div className="flex items-center mt-2 text-xs text-gray-400">
              <span>{formatDate(presentation.updated_at)}</span>
              <span className="mx-2">•</span>
              <span>{presentation.slide_count} 页</span>
              {presentation.is_public && (
                <>
                  <span className="mx-2">•</span>
                  <span className="text-green-600">公开</span>
                </>
              )}
            </div>
          </div>

          {/* 操作菜单 */}
          <div className="relative ml-2">
            <button
              onClick={handleDropdownToggle}
              className="p-1 rounded-full hover:bg-gray-100 transition-colors"
              aria-label="更多操作"
            >
              <MoreVertical className="h-4 w-4 text-gray-400" />
            </button>

            {/* 下拉菜单 */}
            {showDropdown && (
              <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg ring-1 ring-black ring-opacity-5 z-10">
                <div className="py-1">
                  <button
                    onClick={(e) =>
                      handleMenuAction(e, () => onView(presentation.id))
                    }
                    className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                  >
                    <Eye className="mr-3 h-4 w-4" />
                    预览
                  </button>
                  <button
                    onClick={(e) =>
                      handleMenuAction(e, () => onEdit(presentation.id))
                    }
                    className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                  >
                    <Edit className="mr-3 h-4 w-4" />
                    编辑
                  </button>
                  <button
                    onClick={(e) =>
                      handleMenuAction(e, () => onDelete(presentation.id))
                    }
                    className="flex items-center w-full px-4 py-2 text-sm text-red-600 hover:bg-red-50 transition-colors"
                  >
                    <Trash2 className="mr-3 h-4 w-4" />
                    删除
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default PresentationCard;
