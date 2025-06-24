import { createAsyncThunk, createSlice, PayloadAction } from "@reduxjs/toolkit";
import { presentationService } from "../../lib/api/services";
import { Presentation, PresentationDetail } from "../../types";

interface PresentationState {
  presentations: Presentation[];
  currentPresentation: PresentationDetail | null;
  isLoading: boolean;
  error: string | null;
  pagination: {
    page: number;
    limit: number;
    total: number;
    total_pages: number;
  };
}

const initialState: PresentationState = {
  presentations: [],
  currentPresentation: null,
  isLoading: false,
  error: null,
  pagination: {
    page: 1,
    limit: 10,
    total: 0,
    total_pages: 0,
  },
};

// 异步actions
export const fetchPresentations = createAsyncThunk(
  "presentation/fetchPresentations",
  async (params: { page?: number; limit?: number; search?: string } = {}) => {
    return await presentationService.getList(params);
  }
);

export const fetchPresentationDetail = createAsyncThunk(
  "presentation/fetchPresentationDetail",
  async (id: string) => {
    return await presentationService.getDetail(id);
  }
);

export const deletePresentation = createAsyncThunk(
  "presentation/deletePresentation",
  async (id: string) => {
    await presentationService.delete(id);
    return id;
  }
);

export const updatePresentation = createAsyncThunk(
  "presentation/updatePresentation",
  async ({ id, data }: { id: string; data: Partial<Presentation> }) => {
    return await presentationService.update(id, data);
  }
);

const presentationSlice = createSlice({
  name: "presentation",
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    clearCurrentPresentation: (state) => {
      state.currentPresentation = null;
    },
    updatePresentationInList: (state, action: PayloadAction<Presentation>) => {
      const index = state.presentations.findIndex(
        (p) => p.id === action.payload.id
      );
      if (index !== -1) {
        state.presentations[index] = action.payload;
      }
    },
    setPagination: (
      state,
      action: PayloadAction<{ page: number; limit?: number }>
    ) => {
      state.pagination.page = action.payload.page;
      if (action.payload.limit) {
        state.pagination.limit = action.payload.limit;
      }
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch presentations
      .addCase(fetchPresentations.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchPresentations.fulfilled, (state, action) => {
        state.isLoading = false;
        state.presentations = action.payload.data;
        state.pagination = action.payload.pagination;
      })
      .addCase(fetchPresentations.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.error.message || "获取演示文稿列表失败";
      })
      // Fetch presentation detail
      .addCase(fetchPresentationDetail.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchPresentationDetail.fulfilled, (state, action) => {
        state.isLoading = false;
        state.currentPresentation = action.payload;
      })
      .addCase(fetchPresentationDetail.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.error.message || "获取演示文稿详情失败";
      })
      // Delete presentation
      .addCase(deletePresentation.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(deletePresentation.fulfilled, (state, action) => {
        state.isLoading = false;
        state.presentations = state.presentations.filter(
          (p) => p.id !== action.payload
        );
        // 更新分页信息
        state.pagination.total = Math.max(0, state.pagination.total - 1);
        state.pagination.total_pages = Math.ceil(
          state.pagination.total / state.pagination.limit
        );
      })
      .addCase(deletePresentation.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.error.message || "删除演示文稿失败";
      })
      // Update presentation
      .addCase(updatePresentation.pending, (state) => {
        state.error = null;
      })
      .addCase(updatePresentation.fulfilled, (state, action) => {
        // 将PresentationDetail转换为Presentation用于列表显示
        const presentationDetail = action.payload;
        const index = state.presentations.findIndex(
          (p) => p.id === presentationDetail.presentation.id
        );
        if (index !== -1) {
          // 只更新基本字段，保持列表项的结构
          state.presentations[index] = {
            ...state.presentations[index],
            title: presentationDetail.presentation.title,
            description: presentationDetail.presentation.description,
            theme_id:
              presentationDetail.presentation.theme_settings?.name || "",
            updated_at: presentationDetail.presentation.updated_at,
          };
        }
      })
      .addCase(updatePresentation.rejected, (state, action) => {
        state.error = action.error.message || "更新演示文稿失败";
      });
  },
});

export const {
  clearError,
  clearCurrentPresentation,
  updatePresentationInList,
  setPagination,
} = presentationSlice.actions;
export default presentationSlice.reducer;
