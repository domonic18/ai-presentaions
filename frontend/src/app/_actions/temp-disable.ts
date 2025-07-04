/**
 * 临时禁用Server Actions
 * 这些功能将在阶段二重新实现，通过API调用后端
 */

export const ACTIONS_DISABLED = true;

// 临时的空实现，防止构建错误
export async function placeholder() {
  throw new Error("此功能暂时禁用，将在后续版本中通过API实现");
}
