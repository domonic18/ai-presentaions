import type {
  AIModel,
  AIModelsResponse,
  AuthTokens,
  GenerateRequest,
  GenerateResponse,
  GenerationStatus,
  IconSearchRequest,
  IconSearchResponse,
  OutlineResponse,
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

  register: async (data: RegisterRequest): Promise<User> => {
    const response = await apiClient.post<User>("/auth/register", data);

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
  // 获取演示文稿列表
  getList: async (params?: {
    page?: number;
    limit?: number;
    search?: string;
  }): Promise<PaginatedResponse<Presentation>> => {
    const queryParams = new URLSearchParams();
    if (params?.page) queryParams.append("page", params.page.toString());
    if (params?.limit) queryParams.append("limit", params.limit.toString());
    if (params?.search) queryParams.append("search", params.search);

    const response = await apiClient.get<PaginatedResponse<Presentation>>(
      `/presentations?${queryParams.toString()}`
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as PaginatedResponse<Presentation>;
  },

  // 获取演示文稿详情
  getDetail: async (id: string): Promise<PresentationDetail> => {
    const response = await apiClient.get<PresentationDetail>(
      `/presentations/${id}`
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as PresentationDetail;
  },

  // 创建演示文稿
  create: async (data: {
    title: string;
    description: string;
    theme_id?: string;
  }): Promise<Presentation> => {
    const response = await apiClient.post<Presentation>("/presentations", data);

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as Presentation;
  },

  // 更新演示文稿
  update: async (
    id: string,
    data: Partial<{
      title: string;
      description: string;
      theme_id: string;
    }>
  ): Promise<PresentationDetail> => {
    const response = await apiClient.put<PresentationDetail>(
      `/presentations/${id}`,
      data
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as PresentationDetail;
  },

  // 删除演示文稿
  delete: async (id: string): Promise<void> => {
    const response = await apiClient.delete(`/presentations/${id}`);

    if (response.error) {
      throw new Error(response.error.message);
    }
  },

  // 生成大纲
  generateOutline: async (data: GenerateRequest): Promise<OutlineResponse> => {
    const response = await apiClient.post<OutlineResponse>(
      "/generate/outline",
      data,
      {
        timeout: 120000, // 2分钟超时，适合AI生成操作
      }
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as OutlineResponse;
  },

  // AI生成演示文稿
  generate: async (data: GenerateRequest): Promise<GenerateResponse> => {
    const response = await apiClient.post<GenerateResponse>(
      "/generate/create",
      data,
      {
        timeout: 60000, // 1分钟超时，创建生成任务的操作相对较快
      }
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as GenerateResponse;
  },

  // 获取生成状态
  getGenerationStatus: async (
    sessionToken: string
  ): Promise<GenerationStatus> => {
    const response = await apiClient.get<GenerationStatus>(
      `/generate/status/${sessionToken}`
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
    return apiClient.createSSEConnection("/generate/stream", {
      presentation_id: presentationId,
      session_token: sessionToken,
    });
  },
};

// AI模型服务
export const modelService = {
  // 获取可用模型列表
  getModels: async (type?: "text" | "image"): Promise<AIModelsResponse> => {
    const queryParams = type ? `?type=${type}` : "";
    const response = await apiClient.get<AIModelsResponse>(
      `/models${queryParams}`
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    const data = response.data as AIModelsResponse;

    // 如果请求了特定类型，但返回的是完整结构，则进行转换
    if (type && data.text_models && !data.models) {
      let models: AIModel[] = [];

      if (type === "text" && data.text_models) {
        models = data.text_models;
      } else if (type === "image" && data.image_models) {
        models = data.image_models;
      }

      return {
        models,
        type,
      };
    }

    return data;
  },
};

// 主题服务
export const themeService = {
  // 获取可用主题列表
  getThemes: async (): Promise<ThemesResponse> => {
    const response = await apiClient.get<ThemesResponse>("/themes");

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as ThemesResponse;
  },

  // 应用主题到演示文稿
  applyTheme: async (
    presentationId: string,
    themeId: string
  ): Promise<PresentationDetail> => {
    const response = await apiClient.put<PresentationDetail>(
      `/presentations/${presentationId}/theme`,
      { theme_id: themeId }
    );

    if (response.error) {
      throw new Error(response.error.message);
    }

    return response.data as PresentationDetail;
  },
};

// 文件服务
export const fileService = {
  // 上传文件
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
  // 搜索图标
  search: async (data: IconSearchRequest): Promise<IconSearchResponse> => {
    const response = await apiClient.post<IconSearchResponse>(
      "/icons/search",
      data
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
