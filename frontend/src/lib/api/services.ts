import {
  AIModelsResponse,
  AuthTokens,
  GenerateRequest,
  GenerateResponse,
  GenerationStatus,
  IconSearchRequest,
  IconSearchResponse,
  PaginatedResponse,
  Presentation,
  PresentationDetail,
  RegisterRequest,
  ThemesResponse,
  UploadResponse,
  User,
} from "../../types";
import { apiClient } from "./client";

// 认证服务
export const authService = {
  login: async (email: string, password: string): Promise<AuthTokens> => {
    const response = await apiClient.postForm<AuthTokens>("/auth/login", {
      username: email,
      password,
    });

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as AuthTokens;
  },

  register: async (userData: RegisterRequest): Promise<User> => {
    const response = await apiClient.post<User>("/auth/register", userData);

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as User;
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await apiClient.get<User>("/users/me");

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as User;
  },
};

// 演示文稿服务
export const presentationService = {
  list: async (
    params: {
      page?: number;
      limit?: number;
      search?: string;
    } = {}
  ): Promise<PaginatedResponse<Presentation>> => {
    const searchParams = new URLSearchParams();
    if (params.page) searchParams.append("page", params.page.toString());
    if (params.limit) searchParams.append("limit", params.limit.toString());
    if (params.search) searchParams.append("search", params.search);

    const url = `/presentations${
      searchParams.toString() ? `?${searchParams}` : ""
    }`;
    const response = await apiClient.get<PaginatedResponse<Presentation>>(url);

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as PaginatedResponse<Presentation>;
  },

  getDetail: async (id: string): Promise<PresentationDetail> => {
    const response = await apiClient.get<PresentationDetail>(
      `/presentations/${id}`
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as PresentationDetail;
  },

  delete: async (id: string): Promise<void> => {
    const response = await apiClient.delete(`/presentations/${id}`);

    if (response.error) {
      throw new Error(response.error.message);
    }
  },

  update: async (
    id: string,
    data: Partial<Presentation>
  ): Promise<Presentation> => {
    const response = await apiClient.put<Presentation>(
      `/presentations/${id}`,
      data
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as Presentation;
  },

  generate: async (data: GenerateRequest): Promise<GenerateResponse> => {
    const response = await apiClient.post<GenerateResponse>(
      "/presentations/generate",
      data
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as GenerateResponse;
  },

  getGenerationStatus: async (
    sessionToken: string
  ): Promise<GenerationStatus> => {
    const response = await apiClient.get<GenerationStatus>(
      `/presentations/generate/status/${sessionToken}`
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as GenerationStatus;
  },

  createStreamConnection: (
    presentationId: string,
    sessionToken: string
  ): EventSource => {
    return apiClient.createSSEConnection("/presentations/generate/stream", {
      presentation_id: presentationId,
      session_token: sessionToken,
    });
  },
};

// AI模型服务
export const modelService = {
  getModels: async (type?: "text" | "image"): Promise<AIModelsResponse> => {
    const searchParams = new URLSearchParams();
    if (type) searchParams.append("type", type);

    const url = `/models${searchParams.toString() ? `?${searchParams}` : ""}`;
    const response = await apiClient.get<AIModelsResponse>(url);

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as AIModelsResponse;
  },
};

// 文件上传服务
export const fileService = {
  upload: async (file: File): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append("file", file);

    const response = await apiClient.upload<UploadResponse>(
      "/files/upload",
      formData
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as UploadResponse;
  },
};

// 图标服务
export const iconService = {
  search: async (
    queries: string[],
    limit = 5,
    categories?: string[]
  ): Promise<IconSearchResponse> => {
    const requestData: IconSearchRequest = {
      queries,
      limit,
      categories,
    };

    const response = await apiClient.post<IconSearchResponse>(
      "/icons/search",
      requestData
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as IconSearchResponse;
  },

  getCategories: async (): Promise<{ categories: string[] }> => {
    const response = await apiClient.get<{ categories: string[] }>(
      "/icons/categories"
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as { categories: string[] };
  },
};

// 主题服务
export const themeService = {
  getThemes: async (): Promise<ThemesResponse> => {
    const response = await apiClient.get<ThemesResponse>("/themes");

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as ThemesResponse;
  },
};
