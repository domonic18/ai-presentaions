import { createSlice, PayloadAction } from "@reduxjs/toolkit";
import { ThemeColors, ThemeType } from "../../types/slide";

// 预定义主题颜色
export const THEME_COLORS: Record<ThemeType, ThemeColors> = {
  light: {
    primary: "#1F2937",
    secondary: "#374151",
    background: "#F9FAFB",
    surface: "#FFFFFF",
    text: "#111827",
    textSecondary: "#6B7280",
    accent: "#3B82F6",
    border: "#E5E7EB",
  },
  dark: {
    primary: "#F9FAFB",
    secondary: "#E5E7EB",
    background: "#1F2937",
    surface: "#374151",
    text: "#F9FAFB",
    textSecondary: "#D1D5DB",
    accent: "#60A5FA",
    border: "#4B5563",
  },
  cream: {
    primary: "#7C2D12",
    secondary: "#A16207",
    background: "#FEF7ED",
    surface: "#FFFBEB",
    text: "#78350F",
    textSecondary: "#A16207",
    accent: "#EA580C",
    border: "#FED7AA",
  },
  royal_blue: {
    primary: "#F1F5F9",
    secondary: "#CBD5E1",
    background: "#0F172A",
    surface: "#1E293B",
    text: "#F1F5F9",
    textSecondary: "#94A3B8",
    accent: "#3B82F6",
    border: "#334155",
  },
  faint_yellow: {
    primary: "#78350F",
    secondary: "#A16207",
    background: "#FFFBEB",
    surface: "#FEF3C7",
    text: "#78350F",
    textSecondary: "#A16207",
    accent: "#F59E0B",
    border: "#FDE68A",
  },
  light_red: {
    primary: "#7F1D1D",
    secondary: "#B91C1C",
    background: "#FEF2F2",
    surface: "#FFFFFF",
    text: "#7F1D1D",
    textSecondary: "#B91C1C",
    accent: "#EF4444",
    border: "#FECACA",
  },
  dark_pink: {
    primary: "#581C87",
    secondary: "#7C3AED",
    background: "#FAF5FF",
    surface: "#F3E8FF",
    text: "#581C87",
    textSecondary: "#7C3AED",
    accent: "#A855F7",
    border: "#DDD6FE",
  },
  custom: {
    primary: "#1F2937",
    secondary: "#374151",
    background: "#F9FAFB",
    surface: "#FFFFFF",
    text: "#111827",
    textSecondary: "#6B7280",
    accent: "#3B82F6",
    border: "#E5E7EB",
  },
};

interface ThemeState {
  currentTheme: ThemeType;
  currentColors: ThemeColors;
  customColors: ThemeColors;
  isCustomTheme: boolean;
}

const initialState: ThemeState = {
  currentTheme: "light",
  currentColors: THEME_COLORS.light,
  customColors: THEME_COLORS.custom,
  isCustomTheme: false,
};

const themeSlice = createSlice({
  name: "theme",
  initialState,
  reducers: {
    // 设置主题
    setTheme: (state, action: PayloadAction<ThemeType>) => {
      const themeName = action.payload;
      state.currentTheme = themeName;

      if (themeName === "custom") {
        state.currentColors = state.customColors;
        state.isCustomTheme = true;
      } else {
        state.currentColors = THEME_COLORS[themeName];
        state.isCustomTheme = false;
      }
    },

    // 设置主题颜色（包含主题名称）
    setThemeColors: (
      state,
      action: PayloadAction<ThemeColors & { theme: ThemeType }>
    ) => {
      const { theme, ...colors } = action.payload;
      state.currentTheme = theme;
      state.currentColors = colors;

      if (theme === "custom") {
        state.customColors = colors;
        state.isCustomTheme = true;
      } else {
        state.isCustomTheme = false;
      }
    },

    // 更新自定义主题颜色
    updateCustomColors: (
      state,
      action: PayloadAction<Partial<ThemeColors>>
    ) => {
      state.customColors = {
        ...state.customColors,
        ...action.payload,
      };

      if (state.isCustomTheme) {
        state.currentColors = state.customColors;
      }
    },

    // 重置为默认主题
    resetTheme: (state) => {
      state.currentTheme = "light";
      state.currentColors = THEME_COLORS.light;
      state.isCustomTheme = false;
    },

    // 应用CSS变量到DOM
    applyCSSVariables: (state) => {
      if (typeof window !== "undefined") {
        const root = document.documentElement;
        const theme = state.currentTheme;
        const colors = state.currentColors;

        Object.entries(colors).forEach(([key, value]) => {
          const cssKey = key.replace(/[A-Z]/g, (m) => "-" + m.toLowerCase());
          root.style.setProperty(`--${theme}-${cssKey}`, value);
        });
      }
    },
  },
});

// 选择器函数
export const selectCurrentTheme = (state: { theme: ThemeState }) =>
  state.theme.currentTheme;
export const selectCurrentColors = (state: { theme: ThemeState }) =>
  state.theme.currentColors;
export const selectIsCustomTheme = (state: { theme: ThemeState }) =>
  state.theme.isCustomTheme;
export const selectCustomColors = (state: { theme: ThemeState }) =>
  state.theme.customColors;

export const {
  setTheme,
  setThemeColors,
  updateCustomColors,
  resetTheme,
  applyCSSVariables,
} = themeSlice.actions;

export default themeSlice.reducer;
