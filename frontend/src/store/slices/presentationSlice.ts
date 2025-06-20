import { createAsyncThunk, createSlice, PayloadAction } from "@reduxjs/toolkit";
import {
  PaginatedResponse,
  Presentation,
  PresentationDetail,
} from "../../types";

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
    const searchParams = new URLSearchParams();
    if (params.page) searchParams.append("page", params.page.toString());
    if (params.limit) searchParams.append("limit", params.limit.toString());
    if (params.search) searchParams.append("search", params.search);

    const response = await fetch(`/api/v1/presentations?${searchParams}`);

    if (!response.ok) {
      throw new Error("获取演示文稿列表失败");
    }

    return response.json() as Promise<PaginatedResponse<Presentation>>;
  }
);

export const fetchPresentationDetail = createAsyncThunk(
  "presentation/fetchPresentationDetail",
  async (id: string) => {
    const response = await fetch(`/api/v1/presentations/${id}`);

    if (!response.ok) {
      throw new Error("获取演示文稿详情失败");
    }

    return response.json() as Promise<PresentationDetail>;
  }
);

export const deletePresentation = createAsyncThunk(
  "presentation/deletePresentation",
  async (id: string) => {
    const response = await fetch(`/api/v1/presentations/${id}`, {
      method: "DELETE",
    });

    if (!response.ok) {
      throw new Error("删除演示文稿失败");
    }

    return id;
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
      })
      .addCase(deletePresentation.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.error.message || "删除演示文稿失败";
      });
  },
});

export const {
  clearError,
  clearCurrentPresentation,
  updatePresentationInList,
} = presentationSlice.actions;
export default presentationSlice.reducer;
