import { Presentation, PresentationDetail } from "../../types";

/**
 * 将 PresentationDetail 转换为 Presentation 用于列表显示
 */
export const transformPresentationDetailToListItem = (
  detail: PresentationDetail
): Presentation => {
  return {
    id: detail.presentation.id,
    title: detail.presentation.title,
    description: detail.presentation.description || "",
    theme_id: detail.presentation.theme_settings?.name || "default",
    user_id: "", // 列表项中通常不需要用户ID
    slide_count: detail.slides?.length || 0,
    is_public: false, // 默认值，如果需要可以从其他地方获取
    created_at: detail.presentation.created_at,
    updated_at: detail.presentation.updated_at,
  };
};

/**
 * 批量转换 PresentationDetail 数组为 Presentation 数组
 */
export const transformPresentationDetailsToList = (
  details: PresentationDetail[]
): Presentation[] => {
  return details.map(transformPresentationDetailToListItem);
};

/**
 * 更新列表中的演示文稿项
 */
export const updatePresentationInList = (
  presentations: Presentation[],
  updatedDetail: PresentationDetail
): Presentation[] => {
  const updatedPresentation =
    transformPresentationDetailToListItem(updatedDetail);

  return presentations.map((presentation) =>
    presentation.id === updatedPresentation.id
      ? { ...presentation, ...updatedPresentation }
      : presentation
  );
};

/**
 * 计算分页信息
 */
export const calculatePagination = (
  currentPagination: {
    page: number;
    limit: number;
    total: number;
    total_pages: number;
  },
  deletedCount = 1
) => {
  const newTotal = Math.max(0, currentPagination.total - deletedCount);
  const newTotalPages = Math.ceil(newTotal / currentPagination.limit);

  return {
    ...currentPagination,
    total: newTotal,
    total_pages: newTotalPages,
  };
};
