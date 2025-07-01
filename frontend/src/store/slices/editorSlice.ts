import { createSlice, PayloadAction } from "@reduxjs/toolkit";
import { Slide } from "../../types";

interface EditorState {
  currentSlideIndex: number;
  slides: Slide[];
  isEditing: boolean;
  isDirty: boolean;
  selectedElementId: string | null;
  clipboardData: unknown | null;
  history: {
    past: Slide[][];
    present: Slide[];
    future: Slide[][];
  };
}

const initialState: EditorState = {
  currentSlideIndex: 0,
  slides: [],
  isEditing: false,
  isDirty: false,
  selectedElementId: null,
  clipboardData: null,
  history: {
    past: [],
    present: [],
    future: [],
  },
};

const editorSlice = createSlice({
  name: "editor",
  initialState,
  reducers: {
    setSlides: (state, action: PayloadAction<Slide[]>) => {
      state.slides = action.payload;
      state.history.present = action.payload;
      state.history.past = [];
      state.history.future = [];
      state.isDirty = false;
    },
    setCurrentSlideIndex: (state, action: PayloadAction<number>) => {
      state.currentSlideIndex = action.payload;
    },
    updateSlide: (
      state,
      action: PayloadAction<{ index: number; slide: Partial<Slide> }>
    ) => {
      const { index, slide } = action.payload;
      if (state.slides[index]) {
        // 保存历史状态
        state.history.past.push([...state.slides]);
        state.history.future = [];

        // 更新幻灯片
        state.slides[index] = { ...state.slides[index], ...slide };
        state.history.present = [...state.slides];
        state.isDirty = true;
      }
    },
    addSlide: (
      state,
      action: PayloadAction<{ slide: Slide; index?: number }>
    ) => {
      const { slide, index } = action.payload;
      const insertIndex = index ?? state.slides.length;

      // 保存历史状态
      state.history.past.push([...state.slides]);
      state.history.future = [];

      // 插入新幻灯片
      state.slides.splice(insertIndex, 0, slide);

      // 更新所有后续幻灯片的索引
      state.slides.forEach((s, i) => {
        s.slide_index = i;
      });

      state.history.present = [...state.slides];
      state.isDirty = true;
    },
    deleteSlide: (state, action: PayloadAction<number>) => {
      const index = action.payload;
      if (state.slides.length > 1 && state.slides[index]) {
        // 保存历史状态
        state.history.past.push([...state.slides]);
        state.history.future = [];

        // 删除幻灯片
        state.slides.splice(index, 1);

        // 更新所有后续幻灯片的索引
        state.slides.forEach((s, i) => {
          s.slide_index = i;
        });

        // 调整当前选中的幻灯片索引
        if (state.currentSlideIndex >= state.slides.length) {
          state.currentSlideIndex = state.slides.length - 1;
        }

        state.history.present = [...state.slides];
        state.isDirty = true;
      }
    },
    reorderSlides: (
      state,
      action: PayloadAction<{ fromIndex: number; toIndex: number }>
    ) => {
      const { fromIndex, toIndex } = action.payload;

      // 保存历史状态
      state.history.past.push([...state.slides]);
      state.history.future = [];

      // 移动幻灯片
      const [movedSlide] = state.slides.splice(fromIndex, 1);
      state.slides.splice(toIndex, 0, movedSlide);

      // 更新所有幻灯片的索引
      state.slides.forEach((s, i) => {
        s.slide_index = i;
      });

      state.history.present = [...state.slides];
      state.isDirty = true;
    },
    setSelectedElementId: (state, action: PayloadAction<string | null>) => {
      state.selectedElementId = action.payload;
    },
    setClipboardData: (state, action: PayloadAction<unknown>) => {
      state.clipboardData = action.payload;
    },
    undo: (state) => {
      if (state.history.past.length > 0) {
        const previous = state.history.past.pop()!;
        state.history.future.unshift([...state.slides]);
        state.slides = previous;
        state.history.present = previous;
        state.isDirty = true;
      }
    },
    redo: (state) => {
      if (state.history.future.length > 0) {
        const next = state.history.future.shift()!;
        state.history.past.push([...state.slides]);
        state.slides = next;
        state.history.present = next;
        state.isDirty = true;
      }
    },
    setEditing: (state, action: PayloadAction<boolean>) => {
      state.isEditing = action.payload;
    },
    markAsSaved: (state) => {
      state.isDirty = false;
    },
  },
});

export const {
  setSlides,
  setCurrentSlideIndex,
  updateSlide,
  addSlide,
  deleteSlide,
  reorderSlides,
  setSelectedElementId,
  setClipboardData,
  undo,
  redo,
  setEditing,
  markAsSaved,
} = editorSlice.actions;

export default editorSlice.reducer;
