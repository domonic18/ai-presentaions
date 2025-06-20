import { createSlice, PayloadAction } from "@reduxjs/toolkit";
import { Theme } from "../../types";

interface ThemeState {
  currentTheme: Theme | null;
  availableThemes: Theme[];
  customColors: {
    primary: string;
    secondary: string;
    accent: string;
    background: string;
    text: string;
  };
  isLoading: boolean;
  error: string | null;
}

const initialState: ThemeState = {
  currentTheme: null,
  availableThemes: [],
  customColors: {
    primary: "#4339e6",
    secondary: "#f5f7fb",
    accent: "#f59e0b",
    background: "#ffffff",
    text: "#1f2937",
  },
  isLoading: false,
  error: null,
};

const themeSlice = createSlice({
  name: "theme",
  initialState,
  reducers: {
    setCurrentTheme: (state, action: PayloadAction<Theme>) => {
      state.currentTheme = action.payload;
      // 更新CSS变量
      if (typeof document !== "undefined") {
        const root = document.documentElement;
        root.style.setProperty(
          "--color-primary",
          action.payload.color_scheme.primary
        );
        root.style.setProperty(
          "--color-secondary",
          action.payload.color_scheme.secondary
        );
      }
    },
    setAvailableThemes: (state, action: PayloadAction<Theme[]>) => {
      state.availableThemes = action.payload;
    },
    updateCustomColors: (
      state,
      action: PayloadAction<Partial<ThemeState["customColors"]>>
    ) => {
      state.customColors = { ...state.customColors, ...action.payload };

      // 更新CSS变量
      if (typeof document !== "undefined") {
        const root = document.documentElement;
        Object.entries(action.payload).forEach(([key, value]) => {
          if (value) {
            root.style.setProperty(
              `--color-${key.replace(/([A-Z])/g, "-$1").toLowerCase()}`,
              value
            );
          }
        });
      }
    },
    resetToDefaultTheme: (state) => {
      state.currentTheme = null;
      state.customColors = {
        primary: "#4339e6",
        secondary: "#f5f7fb",
        accent: "#f59e0b",
        background: "#ffffff",
        text: "#1f2937",
      };

      // 重置CSS变量
      if (typeof document !== "undefined") {
        const root = document.documentElement;
        root.style.setProperty("--color-primary", "#4339e6");
        root.style.setProperty("--color-secondary", "#f5f7fb");
        root.style.setProperty("--color-accent", "#f59e0b");
        root.style.setProperty("--color-background", "#ffffff");
        root.style.setProperty("--color-text", "#1f2937");
      }
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
  },
});

export const {
  setCurrentTheme,
  setAvailableThemes,
  updateCustomColors,
  resetToDefaultTheme,
  setLoading,
  setError,
} = themeSlice.actions;

export default themeSlice.reducer;
