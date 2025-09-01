// 统一维护的模型提供商列表
// 现在使用共享配置文件，避免前后端配置重复

export { 
  COMMON_PROVIDERS, 
  type ProviderType,
  getProviderType,
  getProviderMetadata
} from './provider-config';