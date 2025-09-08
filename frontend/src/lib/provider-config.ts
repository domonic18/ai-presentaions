// 提供商配置工具 - 通过API动态获取配置
// 避免前后端配置重复，统一维护在 config/providers.json

import { API_ENDPOINTS } from "./api-config";

// 提供商配置接口
export interface ProviderMetadata {
  displayName: string;
  description: string;
  supportedModels: string[];
}

export interface ProviderConfig {
  providerMappings: Record<string, string>;
  providerMetadata: Record<string, ProviderMetadata>;
  frontendProviders: string[];
}

// 默认配置（开发时使用）
const DEFAULT_CONFIG: ProviderConfig = {
  providerMappings: {
    "OpenAI Compatible": "openai",
    "通义千问": "qwen",
    "火山引擎方舟": "volcengine_ark",
    "OpenRouter Gemini": "openrouter_gemini"
  },
  providerMetadata: {
    "openai": {
      displayName: "OpenAI Compatible",
      description: "OpenAI兼容接口，支持DALL-E等模型",
      supportedModels: ["dall-e-3", "dall-e-2"]
    },
    "qwen": {
      displayName: "通义千问",
      description: "阿里云通义千问文生图API",
      supportedModels: ["qwen-image", "qwen-image-vl", "tongyi-image"]
    },
    "volcengine_ark": {
      displayName: "火山引擎方舟",
      description: "火山引擎方舟文生图API，支持豆包Seedream等模型",
      supportedModels: ["doubao-seedream-3-0-t2i-250415", "doubao-seedream-3-0-t2i", "doubao-seedream-2-0-t2i", "doubao-seedream-1-0-t2i"]
    }
  },
  frontendProviders: [
    "OpenAI Compatible", 
    "通义千问",
    "火山引擎方舟"
  ]
};

// 配置缓存
let configCache: ProviderConfig | null = null;

// 通过API加载配置
async function fetchProviderConfig(): Promise<ProviderConfig> {
  try {
    const response = await fetch(API_ENDPOINTS.CONFIG);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const result: unknown = await response.json();
    
    // 类型安全的响应检查
    if (typeof result === 'object' && result !== null && 
        'success' in result && result.success === true &&
        'data' in result && typeof result.data === 'object' && result.data !== null) {
      return result.data as ProviderConfig;
    }
    throw new Error('Invalid response format');
  } catch (error) {
    console.warn('无法通过API加载提供商配置，使用默认配置:', error);
    return DEFAULT_CONFIG;
  }
}

// 获取配置（带缓存）
async function getConfig(): Promise<ProviderConfig> {
  if (configCache) {
    return configCache;
  }
  
  // 在浏览器环境中使用API获取配置
  if (typeof window !== 'undefined') {
    configCache = await fetchProviderConfig();
  } else {
    // 在服务器端渲染时使用默认配置
    configCache = DEFAULT_CONFIG;
  }
  
  return configCache;
}

// 获取前端提供商列表
export async function getFrontendProviders(): Promise<string[]> {
  const config = await getConfig();
  return config.frontendProviders;
}

// 获取提供商类型映射
export async function getProviderType(providerName: string): Promise<string> {
  const config = await getConfig();
  
  // 精确匹配
  if (config.providerMappings[providerName]) {
    return config.providerMappings[providerName];
  }
  
  // 小写匹配
  const lowerName = providerName.toLowerCase();
  for (const [frontendName, backendType] of Object.entries(config.providerMappings)) {
    if (frontendName.toLowerCase() === lowerName) {
      return backendType;
    }
  }
  
  // 默认返回 openai
  return 'openai';
}

// 获取提供商元数据
export async function getProviderMetadata(providerType: string): Promise<ProviderMetadata> {
  const config = await getConfig();
  return config.providerMetadata[providerType] ?? {
    displayName: providerType,
    description: '',
    supportedModels: []
  };
}

// 预定义的常用提供商列表（用于类型定义）
export const COMMON_PROVIDERS = [
  "OpenAI Compatible", 
  "通义千问",
  "火山引擎方舟"
] as const;

export type ProviderType = typeof COMMON_PROVIDERS[number];