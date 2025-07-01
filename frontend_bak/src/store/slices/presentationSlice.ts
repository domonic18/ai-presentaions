import { createAsyncThunk, createSlice, PayloadAction } from "@reduxjs/toolkit";
import { Presentation, PresentationData, Slide } from "../../types/slide";

// 分页接口
export interface Pagination {
  page: number;
  limit: number;
  total: number;
  totalPages: number;
}

// 演示文稿生成状态
export interface PresentationGenerationState {
  // 单个演示文稿编辑相关
  presentationData: PresentationData | null;
  isStreaming: boolean;
  currentSlide: number;
  selectedSlide: number;
  isLoading: boolean;
  error: string | null;

  // 演示文稿列表管理相关
  presentations: Presentation[];
  pagination: Pagination;
  isLoadingList: boolean;
  listError: string | null;
}

const initialState: PresentationGenerationState = {
  // 单个演示文稿编辑
  presentationData: null,
  isStreaming: false,
  currentSlide: 0,
  selectedSlide: 0,
  isLoading: false,
  error: null,

  // 演示文稿列表
  presentations: [],
  pagination: {
    page: 1,
    limit: 12,
    total: 0,
    totalPages: 0,
  },
  isLoadingList: false,
  listError: null,
};

// 异步thunk - 获取演示文稿列表
export const fetchPresentations = createAsyncThunk(
  "presentation/fetchPresentations",
  async (params: { page?: number; limit?: number; search?: string } = {}) => {
    try {
      // 模拟API调用 - 实际应该调用真实的API
      console.log("Fetching presentations with params:", params);

      // 模拟数据
      const mockData = {
        presentations: [
          {
            id: "1",
            title: "AI技术发展报告",
            description: "深度解析人工智能技术的最新发展趋势",
            slide_count: 8,
            created_at: "2024-01-15T08:00:00Z",
            updated_at: "2024-01-15T08:00:00Z",
            user_id: "user-1",
            theme: { name: "light", colors: {} },
            language: "zh-CN",
          },
          {
            id: "2",
            title: "产品策略分析",
            description: "2024年产品发展策略和市场分析",
            slide_count: 12,
            created_at: "2024-01-14T10:30:00Z",
            updated_at: "2024-01-14T10:30:00Z",
            user_id: "user-1",
            theme: { name: "dark", colors: {} },
            language: "zh-CN",
          },
          {
            id: "3",
            title: "团队培训计划",
            description: "Q1团队技能提升和培训安排",
            slide_count: 6,
            created_at: "2024-01-13T14:20:00Z",
            updated_at: "2024-01-13T14:20:00Z",
            user_id: "user-1",
            theme: { name: "blue", colors: {} },
            language: "zh-CN",
          },
        ] as Presentation[],
        pagination: {
          page: params.page || 1,
          limit: params.limit || 12,
          total: 3,
          totalPages: 1,
        },
      };

      return mockData;
    } catch (error) {
      console.error("Error fetching presentations:", error);
      throw error;
    }
  }
);

// 异步thunk - 删除演示文稿
export const deletePresentation = createAsyncThunk(
  "presentation/deletePresentation",
  async (id: string) => {
    try {
      // 模拟API调用
      console.log("Deleting presentation:", id);

      // 模拟删除操作
      await new Promise((resolve) => setTimeout(resolve, 500));

      return id;
    } catch (error) {
      console.error("Error deleting presentation:", error);
      throw error;
    }
  }
);

const presentationGenerationSlice = createSlice({
  name: "presentation",
  initialState,
  reducers: {
    // 设置演示文稿数据
    setPresentationData: (state, action: PayloadAction<PresentationData>) => {
      state.presentationData = action.payload;
      state.error = null;
    },

    // 设置流式生成状态
    setStreaming: (state, action: PayloadAction<boolean>) => {
      state.isStreaming = action.payload;
    },

    // 设置加载状态
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    },

    // 设置错误
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },

    // 设置当前幻灯片索引
    setCurrentSlide: (state, action: PayloadAction<number>) => {
      state.currentSlide = action.payload;
    },

    // 设置选中的幻灯片索引
    setSelectedSlide: (state, action: PayloadAction<number>) => {
      state.selectedSlide = action.payload;
    },

    // 设置分页信息
    setPagination: (state, action: PayloadAction<Partial<Pagination>>) => {
      state.pagination = { ...state.pagination, ...action.payload };
    },

    // 添加幻灯片
    addSlide: (
      state,
      action: PayloadAction<{ slide: Slide; index: number }>
    ) => {
      if (state.presentationData?.slides) {
        const { slide, index } = action.payload;
        // 插入新幻灯片
        state.presentationData.slides.splice(index, 0, slide);
        // 更新后续幻灯片的索引
        state.presentationData.slides.forEach((s, i) => {
          s.index = i;
        });
      }
    },

    // 更新幻灯片
    updateSlide: (
      state,
      action: PayloadAction<{ index: number; slide: Slide }>
    ) => {
      if (state.presentationData?.slides) {
        const { index, slide } = action.payload;
        if (state.presentationData.slides[index]) {
          state.presentationData.slides[index] = slide;
        }
      }
    },

    // 删除幻灯片
    deletePresentationSlide: (state, action: PayloadAction<number>) => {
      if (state.presentationData?.slides) {
        const index = action.payload;
        state.presentationData.slides.splice(index, 1);
        // 更新后续幻灯片的索引
        state.presentationData.slides.forEach((slide, i) => {
          slide.index = i;
        });
        // 调整选中的幻灯片索引
        if (state.selectedSlide >= state.presentationData.slides.length) {
          state.selectedSlide = Math.max(
            0,
            state.presentationData.slides.length - 1
          );
        }
      }
    },

    // 重排幻灯片
    reorderSlides: (
      state,
      action: PayloadAction<{ fromIndex: number; toIndex: number }>
    ) => {
      if (state.presentationData?.slides) {
        const { fromIndex, toIndex } = action.payload;
        const slides = state.presentationData.slides;
        const [movedSlide] = slides.splice(fromIndex, 1);
        slides.splice(toIndex, 0, movedSlide);
        // 更新所有幻灯片的索引
        slides.forEach((slide, i) => {
          slide.index = i;
        });
      }
    },

    // 更新演示文稿信息
    updatePresentationInfo: (
      state,
      action: PayloadAction<Partial<Presentation>>
    ) => {
      if (state.presentationData?.presentation) {
        state.presentationData.presentation = {
          ...state.presentationData.presentation,
          ...action.payload,
        };
      }
    },

    // 清除演示文稿数据
    clearPresentationData: (state) => {
      state.presentationData = null;
      state.isStreaming = false;
      state.currentSlide = 0;
      state.selectedSlide = 0;
      state.isLoading = false;
      state.error = null;
    },

    // 流式更新幻灯片（用于生成过程中的实时更新）
    streamUpdateSlides: (state, action: PayloadAction<Slide[]>) => {
      if (state.presentationData) {
        state.presentationData.slides = action.payload;
      }
    },
  },
  extraReducers: (builder) => {
    // 获取演示文稿列表
    builder
      .addCase(fetchPresentations.pending, (state) => {
        state.isLoadingList = true;
        state.listError = null;
      })
      .addCase(fetchPresentations.fulfilled, (state, action) => {
        state.isLoadingList = false;
        state.presentations = action.payload.presentations;
        state.pagination = action.payload.pagination;
      })
      .addCase(fetchPresentations.rejected, (state, action) => {
        state.isLoadingList = false;
        state.listError = action.error.message || "获取演示文稿列表失败";
      });

    // 删除演示文稿
    builder
      .addCase(deletePresentation.pending, (state) => {
        state.listError = null;
      })
      .addCase(deletePresentation.fulfilled, (state, action) => {
        // 从列表中移除已删除的演示文稿
        state.presentations = state.presentations.filter(
          (p) => p.id !== action.payload
        );
        // 更新总数
        state.pagination.total = Math.max(0, state.pagination.total - 1);
        state.pagination.totalPages = Math.ceil(
          state.pagination.total / state.pagination.limit
        );
      })
      .addCase(deletePresentation.rejected, (state, action) => {
        state.listError = action.error.message || "删除演示文稿失败";
      });
  },
});

export const {
  setPresentationData,
  setStreaming,
  setLoading,
  setError,
  setCurrentSlide,
  setSelectedSlide,
  setPagination,
  addSlide,
  updateSlide,
  deletePresentationSlide,
  reorderSlides,
  updatePresentationInfo,
  clearPresentationData,
  streamUpdateSlides,
} = presentationGenerationSlice.actions;

export default presentationGenerationSlice.reducer;
