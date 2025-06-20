import { configureStore } from "@reduxjs/toolkit";
import authSlice from "./slices/authSlice";
import editorSlice from "./slices/editorSlice";
import presentationSlice from "./slices/presentationSlice";
import themeSlice from "./slices/themeSlice";

export const store = configureStore({
  reducer: {
    auth: authSlice,
    presentation: presentationSlice,
    editor: editorSlice,
    theme: themeSlice,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
