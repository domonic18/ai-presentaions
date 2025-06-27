import { createAsyncThunk, createSlice, PayloadAction } from "@reduxjs/toolkit";
import { authService } from "../../lib/api/services";
import { ERROR_MESSAGES } from "../../lib/constants";
import { AuthTokens, RegisterRequest, User } from "../../types";

interface AuthState {
  user: User | null;
  tokens: AuthTokens | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  isInitialized: boolean;
  error: string | null;
}

const initialState: AuthState = {
  user: null,
  tokens: null,
  isAuthenticated: false,
  isLoading: false,
  isInitialized: false,
  error: null,
};

// 异步actions
export const login = createAsyncThunk(
  "auth/login",
  async (credentials: { email: string; password: string }) => {
    return await authService.login(credentials.email, credentials.password);
  }
);

export const register = createAsyncThunk(
  "auth/register",
  async (userData: RegisterRequest) => {
    return await authService.register(userData);
  }
);

export const fetchCurrentUser = createAsyncThunk(
  "auth/fetchCurrentUser",
  async () => {
    return await authService.getCurrentUser();
  }
);

const authSlice = createSlice({
  name: "auth",
  initialState,
  reducers: {
    logout: (state) => {
      state.user = null;
      state.tokens = null;
      state.isAuthenticated = false;
      state.isInitialized = true;
      state.error = null;
      localStorage.removeItem("auth_tokens");
    },
    clearError: (state) => {
      state.error = null;
    },
    setTokens: (state, action: PayloadAction<AuthTokens>) => {
      state.tokens = action.payload;
      state.isAuthenticated = true;
      state.isInitialized = true;
      localStorage.setItem("auth_tokens", JSON.stringify(action.payload));
    },
    loadTokensFromStorage: (state) => {
      const authData = localStorage.getItem("auth_tokens");
      if (authData) {
        try {
          const tokens = JSON.parse(authData);
          state.tokens = tokens;
          state.isAuthenticated = true;
        } catch (error) {
          console.error("加载认证信息失败:", error);
          localStorage.removeItem("auth_tokens");
          state.isAuthenticated = false;
        }
      } else {
        state.isAuthenticated = false;
      }
      state.isInitialized = true;
    },
  },
  extraReducers: (builder) => {
    builder
      // Login
      .addCase(login.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(login.fulfilled, (state, action) => {
        state.isLoading = false;
        state.tokens = action.payload;
        state.isAuthenticated = true;
        state.isInitialized = true;
        localStorage.setItem("auth_tokens", JSON.stringify(action.payload));
      })
      .addCase(login.rejected, (state, action) => {
        state.isLoading = false;
        state.isInitialized = true;
        state.error = action.error.message || ERROR_MESSAGES.AUTH.LOGIN_FAILED;
      })
      // Register
      .addCase(register.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(register.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload;
        state.isInitialized = true;
        // 注册成功后，用户需要重新登录
        state.tokens = null;
        state.isAuthenticated = false;
      })
      .addCase(register.rejected, (state, action) => {
        state.isLoading = false;
        state.isInitialized = true;
        state.error =
          action.error.message || ERROR_MESSAGES.AUTH.REGISTER_FAILED;
      })
      // Fetch current user
      .addCase(fetchCurrentUser.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(fetchCurrentUser.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload;
        state.isInitialized = true;
      })
      .addCase(fetchCurrentUser.rejected, (state, action) => {
        state.isLoading = false;
        state.isInitialized = true;
        state.error =
          action.error.message || ERROR_MESSAGES.AUTH.USER_INFO_FAILED;
      });
  },
});

export const { logout, clearError, setTokens, loadTokensFromStorage } =
  authSlice.actions;
export default authSlice.reducer;
