import { createAsyncThunk, createSlice, PayloadAction } from "@reduxjs/toolkit";
import { presentationService } from "../../lib/api/services";
import { DEFAULT_VALUES, ERROR_MESSAGES } from "../../lib/constants";
import {
  calculatePagination,
  updatePresentationInList as updateListItem,
} from "../../lib/utils/data-transform";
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
    page: DEFAULT_VALUES.PAGINATION.PAGE,
    limit: DEFAULT_VALUES.PAGINATION.LIMIT,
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
        state.error =
          action.error.message || ERROR_MESSAGES.PRESENTATION.LIST_FAILED;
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
        state.error =
          action.error.message || ERROR_MESSAGES.PRESENTATION.DETAIL_FAILED;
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
        // 使用工具函数计算新的分页信息
        state.pagination = calculatePagination(state.pagination);
      })
      .addCase(deletePresentation.rejected, (state, action) => {
        state.isLoading = false;
        state.error =
          action.error.message || ERROR_MESSAGES.PRESENTATION.DELETE_FAILED;
      })
      // Update presentation
      .addCase(updatePresentation.pending, (state) => {
        state.error = null;
      })
      .addCase(updatePresentation.fulfilled, (state, action) => {
        // 使用工具函数更新列表项
        state.presentations = updateListItem(
          state.presentations,
          action.payload
        );
      })
      .addCase(updatePresentation.rejected, (state, action) => {
        state.error =
          action.error.message || ERROR_MESSAGES.PRESENTATION.UPDATE_FAILED;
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
