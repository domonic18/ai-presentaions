"use client";

import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { Textarea } from "@/components/ui/textarea";
import { API_BASE_URL } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";
import { ArrowLeft, HelpCircle, RefreshCw, Save } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

type ModelType = "text" | "image" | "embedding";

interface TestResult {
  type: string;
  test_prompt?: string;
  response?: string;
  latency_ms: number;
  tokens_used?: number;
  temperature?: number;
  max_tokens?: number;
  model_name?: string;
  base_url?: string;
  test_successful?: boolean;
  status?: string;
  image_size?: string;
  quality?: string;
  image_url?: string;
  test_text?: string;
  embedding_dimensions?: number;
  similarity_score?: number;
}

interface TestResponse {
  success: boolean;
  message: string;
  model_type: string;
  provider: string;
  base_url?: string;
  test_result: TestResult;
}

interface AIModelCreate {
  model_type: ModelType;
  name?: string;
  provider?: string;
  base_url?: string;
  api_key?: string;
  description?: string;
  enabled: boolean;
  is_default: boolean;
  temperature?: number;
  max_tokens?: number;
  quality?: string;
  size?: string;
}

const MODEL_TYPE_LABELS: Record<ModelType, string> = {
  text: "文本模型",
  image: "图像模型",
  embedding: "向量模型",
};

const MODEL_TYPE_DESCRIPTIONS: Record<ModelType, string> = {
  text: "用于文本生成、对话等任务",
  image: "用于图像生成任务",
  embedding: "用于文本向量化、相似度计算等任务",
};

// 使用动态提供商列表配置
import { getFrontendProviders } from "@/lib/provider-config";

// 图像质量选项
const IMAGE_QUALITY_OPTIONS = [
  "standard",
  "hd",
  "ultra-hd",
  "draft",
  "natural",
  "vivid",
];

// 图像尺寸选项
const IMAGE_SIZE_OPTIONS = ["256x256", "512x512", "1024x1024"];

export default function NewModelPage() {
  const router = useRouter();
  const [form, setForm] = useState<AIModelCreate>({
    model_type: "text",
    enabled: true,
    is_default: false,
    temperature: 0.3,
    max_tokens: 8192,
  });
  const [submitting, setSubmitting] = useState(false);
  const [customProvider, setCustomProvider] = useState("");
  const [customQuality, setCustomQuality] = useState("");
  const [customSize, setCustomSize] = useState("");
  const [testing, setTesting] = useState(false);
  const [frontendProviders, setFrontendProviders] = useState<string[]>([]);

  // 自动生成描述信息
  useEffect(() => {
    if (form.name && form.provider && !form.description) {
      const autoDescription = `${form.provider} 的 ${form.name} 模型，用于${MODEL_TYPE_DESCRIPTIONS[form.model_type]}。`;
      setForm((prev) => ({ ...prev, description: autoDescription }));
    }
  }, [form.name, form.provider, form.model_type, form.description]);

  // 获取动态提供商列表
  useEffect(() => {
    const fetchProviders = async () => {
      try {
        const providers = await getFrontendProviders();
        setFrontendProviders(providers);
      } catch (error) {
        console.error("获取提供商列表失败:", error);
      }
    };

    void fetchProviders();
  }, []);

  // 检查是否有复制的模型数据
  useEffect(() => {
    const copiedModel = localStorage.getItem("copiedModel");
    if (copiedModel) {
      try {
        const modelData = JSON.parse(copiedModel) as Partial<AIModelCreate>;

        // 检查提供商是否在预定义列表中
        if (
          modelData.provider &&
          !frontendProviders.includes(modelData.provider)
        ) {
          // 如果不在预定义列表中，设置为"其他"并保存实际值到customProvider
          setCustomProvider(modelData.provider);
          modelData.provider = "其他";
        }

        setForm((prev) => ({
          ...prev,
          ...modelData,
          name: "", // 清空名称，让用户重新输入
          is_default: false, // 复制的模型不设为默认
        }));

        // 清除localStorage中的数据
        localStorage.removeItem("copiedModel");

        // 显示提示信息
        alert("已加载复制的模型配置，请修改模型名称并保存。");
      } catch (e) {
        console.error("解析复制的模型数据失败:", e);
        localStorage.removeItem("copiedModel");
      }
    }
  }, [frontendProviders]);

  const buildJsonHeaders = (): HeadersInit => {
    const token = authClient.getToken();
    const h: Record<string, string> = { "Content-Type": "application/json" };
    if (token) h.Authorization = `Bearer ${token}`;
    return h;
  };

  const submit = async (e?: React.FormEvent) => {
    // 如果是表单提交事件，阻止默认行为
    if (e) {
      e.preventDefault();
    }

    if (!form.name || !form.provider || !form.base_url) {
      alert("请填写必填字段");
      return;
    }

    // 处理自定义提供商
    const finalProvider =
      form.provider === "其他" ? customProvider : form.provider;
    if (form.provider === "其他" && !customProvider.trim()) {
      alert("请输入自定义提供商名称");
      return;
    }

    // 处理自定义质量和尺寸
    const finalQuality =
      form.quality === "custom" ? customQuality : form.quality;
    const finalSize = form.size === "custom" ? customSize : form.size;

    const submitData = {
      ...form,
      provider: finalProvider,
      quality: finalQuality,
      size: finalSize,
    };

    setSubmitting(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/models/admin`, {
        method: "POST",
        headers: buildJsonHeaders(),
        body: JSON.stringify(submitData),
      });

      if (res.ok) {
        router.push("/admin/models");
      } else {
        const errorData: unknown = await res.json();
        const errorMessage =
          typeof errorData === "object" &&
          errorData !== null &&
          "detail" in errorData
            ? String(
                (errorData as { detail?: unknown }).detail ?? res.statusText
              )
            : res.statusText;
        alert(`创建失败: ${errorMessage}`);
      }
    } catch (e) {
      alert("创建失败，请重试");
    } finally {
      setSubmitting(false);
    }
  };

  const handleModelTypeChange = (newType: ModelType) => {
    setForm((prev) => ({
      ...prev,
      model_type: newType,
      // 重置不相关的字段
      temperature: newType === "text" ? 0.3 : undefined,
      max_tokens: newType === "text" ? 8192 : undefined,
      quality: newType === "image" ? "standard" : undefined,
      size: newType === "image" ? "1024x1024" : undefined,
    }));
  };

  const handleProviderChange = (value: string) => {
    setForm((prev) => ({ ...prev, provider: value }));
    if (value !== "其他") {
      setCustomProvider("");
    }
  };

  const handleQualityChange = (value: string) => {
    setForm((prev) => ({ ...prev, quality: value }));
    if (value !== "custom") {
      setCustomQuality("");
    }
  };

  const handleSizeChange = (value: string) => {
    setForm((prev) => ({ ...prev, size: value }));
    if (value !== "custom") {
      setCustomSize("");
    }
  };

  const testModel = async () => {
    if (!form.name || !form.provider || !form.base_url) {
      alert("请填写必填字段");
      return;
    }
    if (!form.api_key?.trim()) {
      alert("测试需要提供 API Key，请在表单中填写后重试。");
      return;
    }

    setTesting(true);
    try {
      console.log("开始测试模型配置:", form);

      const testData = {
        model_type: form.model_type,
        name: form.name, // 添加模型名称
        provider: form.provider,
        base_url: form.base_url,
        api_key: form.api_key, // 添加API密钥
        temperature: form.temperature ?? 0.3,
        max_tokens: form.max_tokens ?? 8192,
        quality: form.quality,
        size: form.size,
      };

      const res = await fetch(`${API_BASE_URL}/api/v1/models/test`, {
        method: "POST",
        headers: buildJsonHeaders(),
        body: JSON.stringify(testData),
      });

      if (res.ok) {
        const responseData: unknown = await res.json();
        const data =
          typeof responseData === "object" && responseData !== null
            ? (responseData as TestResponse)
            : undefined;

        if (!data?.success) {
          const reason =
            typeof data?.test_result === "object"
              ? data.test_result
              : undefined;
          const detail = reason?.response ?? reason?.status ?? "测试未通过";
          alert(`模型测试失败: ${detail}`);
          return;
        }

        // 格式化测试结果显示
        let testMessage = "🎉 模型测试成功！\n\n";
        testMessage += `✅ 模型类型: ${data.model_type}\n`;
        testMessage += `✅ 提供商: ${data.provider}\n`;
        if (data.base_url) {
          testMessage += `✅ Base URL: ${data.base_url}\n`;
        }

        const result = data.test_result;
        if (result) {
          if (result.type === "text") {
            testMessage += `✅ 响应延迟: ${result.latency_ms}ms\n`;
            if (result.tokens_used) {
              testMessage += `✅ 使用Token: ${result.tokens_used}\n`;
            }
            if (result.response) {
              testMessage += `✅ 测试响应: ${result.response}\n`;
            }
          } else if (result.type === "image") {
            testMessage += `✅ 响应延迟: ${result.latency_ms}ms\n`;
            if (result.image_size) {
              testMessage += `✅ 图像尺寸: ${result.image_size}\n`;
            }
            if (result.quality) {
              testMessage += `✅ 图像质量: ${result.quality}\n`;
            }
          } else if (result.type === "embedding") {
            testMessage += `✅ 响应延迟: ${result.latency_ms}ms\n`;
            if (result.embedding_dimensions) {
              testMessage += `✅ 向量维度: ${result.embedding_dimensions}\n`;
            }
          }
        }

        alert(testMessage);
      } else {
        const errorData: unknown = await res.json();
        const errorMessage =
          typeof errorData === "object" &&
          errorData !== null &&
          "detail" in errorData
            ? String(
                (errorData as { detail?: unknown }).detail ?? res.statusText
              )
            : res.statusText;
        alert(`模型测试失败: ${errorMessage}`);
      }
    } catch (e) {
      console.error("测试模型配置时发生错误:", e);
      alert("模型测试失败，请重试");
    } finally {
      setTesting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex items-center gap-4 mb-6">
        <Link
          href="/admin/models"
          className={buttonVariants({ variant: "outline", size: "sm" })}
        >
          <ArrowLeft className="h-4 w-4 mr-2" />
          返回
        </Link>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
          新增模型
        </h1>
      </div>

      <div className="grid gap-6">
        {/* 模型类型选择 */}
        <div className="space-y-4">
          <Label className="text-base font-medium text-gray-900 dark:text-gray-100">
            选择模型类型
          </Label>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {Object.entries(MODEL_TYPE_LABELS).map(([type, label]) => (
              <button
                key={type}
                type="button"
                onClick={() => handleModelTypeChange(type as ModelType)}
                className={`p-4 rounded-lg border-2 transition-all ${
                  form.model_type === type
                    ? "border-blue-500 bg-blue-50 dark:bg-blue-900/20"
                    : "border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600"
                }`}
              >
                <div className="text-left">
                  <div className="font-medium text-gray-900 dark:text-gray-100 mb-1">
                    {label}
                  </div>
                  <div className="text-sm text-gray-600 dark:text-gray-400">
                    {MODEL_TYPE_DESCRIPTIONS[type as ModelType]}
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>

        <form onSubmit={submit} className="space-y-6">
          {/* 基本信息 */}
          <div className="space-y-4">
            <h3 className="text-lg font-medium text-gray-900 dark:text-gray-100 border-b pb-2">
              基本信息
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label
                  htmlFor="name"
                  className="text-sm font-medium text-gray-700 dark:text-gray-300"
                >
                  模型名称 <span className="text-red-500">*</span>
                </Label>
                <Input
                  id="name"
                  name="name"
                  value={form.name ?? ""}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  placeholder="如: gpt-4, claude-3, stable-diffusion"
                  className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                  required
                  autoComplete="off"
                />
              </div>
              <div className="space-y-2">
                <Label
                  htmlFor="provider"
                  className="text-sm font-medium text-gray-700 dark:text-gray-300"
                >
                  提供商 <span className="text-red-500">*</span>
                </Label>
                <Select
                  value={form.provider ?? ""}
                  onValueChange={handleProviderChange}
                >
                  <SelectTrigger className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600">
                    <SelectValue placeholder="选择提供商" />
                  </SelectTrigger>
                  <SelectContent>
                    {frontendProviders.map((provider) => (
                      <SelectItem key={provider} value={provider}>
                        {provider}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                {form.provider === "其他" && (
                  <Input
                    placeholder="请输入提供商名称"
                    value={customProvider}
                    onChange={(e) => setCustomProvider(e.target.value)}
                    className="mt-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                    autoComplete="organization"
                  />
                )}
              </div>
            </div>

            <div className="space-y-2">
              <Label
                htmlFor="base_url"
                className="text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                Base URL <span className="text-red-500">*</span>
              </Label>
              <Input
                id="base_url"
                name="base_url"
                value={form.base_url ?? ""}
                onChange={(e) => setForm({ ...form, base_url: e.target.value })}
                placeholder="如: https://api.openai.com/v1, https://api.anthropic.com"
                className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                required
                autoComplete="url"
              />
            </div>

            <div className="space-y-2">
              <Label
                htmlFor="api_key"
                className="text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                API Key（可选）
              </Label>
              <Input
                id="api_key"
                name="api_key"
                type="password"
                value={form.api_key ?? ""}
                onChange={(e) => setForm({ ...form, api_key: e.target.value })}
                placeholder="请输入模型服务商提供的 API Key"
                className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                autoComplete="new-password"
              />
            </div>

            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <Label
                  htmlFor="description"
                  className="text-sm font-medium text-gray-700 dark:text-gray-300"
                >
                  描述
                </Label>
                <button
                  type="button"
                  className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
                  title="描述信息说明"
                  onClick={() =>
                    alert(
                      "描述信息用于在前端显示模型的用途和特点，建议控制在100字以内，避免内容过长影响显示效果。"
                    )
                  }
                >
                  <HelpCircle className="h-4 w-4" />
                </button>
              </div>
              <Textarea
                id="description"
                name="description"
                value={form.description ?? ""}
                onChange={(e) =>
                  setForm({ ...form, description: e.target.value })
                }
                placeholder="模型的详细描述和用途说明（自动生成，可修改）"
                rows={3}
                maxLength={200}
                className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
              />
              <p className="text-xs text-gray-500 dark:text-gray-400">
                {form.description?.length ?? 0}/200 字符
              </p>
            </div>
          </div>

          {/* 模型特定参数 */}
          {form.model_type === "text" && (
            <div className="space-y-4">
              <h3 className="text-lg font-medium text-gray-900 dark:text-gray-100 border-b pb-2">
                文本模型参数
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label
                    htmlFor="temperature"
                    className="text-sm font-medium text-gray-700 dark:text-gray-300"
                  >
                    Temperature
                  </Label>
                  <Input
                    id="temperature"
                    name="temperature"
                    type="number"
                    step="0.1"
                    min="0"
                    max="2"
                    value={form.temperature ?? 0.3}
                    onChange={(e) => {
                      const parsed = parseFloat(e.target.value);
                      const nextValue = Number.isNaN(parsed) ? 0.3 : parsed;
                      setForm({
                        ...form,
                        temperature: nextValue,
                      });
                    }}
                    className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                    autoComplete="off"
                  />
                  <p className="text-xs text-gray-500 dark:text-gray-400">
                    控制输出的随机性，0.0 最确定，2.0 最随机
                  </p>
                </div>
                <div className="space-y-2">
                  <Label
                    htmlFor="max_tokens"
                    className="text-sm font-medium text-gray-700 dark:text-gray-300"
                  >
                    Max Tokens
                  </Label>
                  <Input
                    id="max_tokens"
                    name="max_tokens"
                    type="number"
                    min="1"
                    max="100000"
                    value={form.max_tokens ?? 8192}
                    onChange={(e) => {
                      const parsed = parseInt(e.target.value, 10);
                      const nextValue = Number.isNaN(parsed) ? 8192 : parsed;
                      setForm({
                        ...form,
                        max_tokens: nextValue,
                      });
                    }}
                    className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                    autoComplete="off"
                  />
                  <p className="text-xs text-gray-500 dark:text-gray-400">
                    单次请求的最大 token 数量
                  </p>
                </div>
              </div>
            </div>
          )}

          {form.model_type === "image" && (
            <div className="space-y-4">
              <h3 className="text-lg font-medium text-gray-900 dark:text-gray-100 border-b pb-2">
                图像模型参数
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label
                    htmlFor="quality"
                    className="text-sm font-medium text-gray-700 dark:text-gray-300"
                  >
                    Quality
                  </Label>
                  <Select
                    value={form.quality ?? "standard"}
                    onValueChange={handleQualityChange}
                  >
                    <SelectTrigger className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {IMAGE_QUALITY_OPTIONS.map((quality) => (
                        <SelectItem key={quality} value={quality}>
                          {quality}
                        </SelectItem>
                      ))}
                      <SelectItem value="custom">自定义</SelectItem>
                    </SelectContent>
                  </Select>
                  {form.quality === "custom" && (
                    <Input
                      placeholder="请输入自定义质量参数"
                      value={customQuality}
                      onChange={(e) => setCustomQuality(e.target.value)}
                      className="mt-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                      autoComplete="off"
                    />
                  )}
                </div>
                <div className="space-y-2">
                  <Label
                    htmlFor="size"
                    className="text-sm font-medium text-gray-700 dark:text-gray-300"
                  >
                    Size
                  </Label>
                  <Select
                    value={form.size ?? "1024x1024"}
                    onValueChange={handleSizeChange}
                  >
                    <SelectTrigger className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {IMAGE_SIZE_OPTIONS.map((size) => (
                        <SelectItem key={size} value={size}>
                          {size}
                        </SelectItem>
                      ))}
                      <SelectItem value="custom">自定义</SelectItem>
                    </SelectContent>
                  </Select>
                  {form.size === "custom" && (
                    <Input
                      placeholder="请输入自定义尺寸，如: 1920x1080"
                      value={customSize}
                      onChange={(e) => setCustomSize(e.target.value)}
                      className="mt-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                      autoComplete="off"
                    />
                  )}
                </div>
              </div>
            </div>
          )}

          {/* 状态设置 */}
          <div className="space-y-4">
            <h3 className="text-lg font-medium text-gray-900 dark:text-gray-100 border-b pb-2">
              状态设置
            </h3>
            <div className="flex items-center justify-between p-4 rounded-lg border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800">
              <div className="space-y-1">
                <Label className="text-sm font-medium text-gray-900 dark:text-gray-100">
                  启用模型
                </Label>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  启用后模型将可用于生成任务
                </p>
              </div>
              <Switch
                checked={form.enabled}
                onCheckedChange={(checked) =>
                  setForm({ ...form, enabled: checked })
                }
              />
            </div>

            <div className="flex items-center justify-between p-4 rounded-lg border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800">
              <div className="space-y-1">
                <Label className="text-sm font-medium text-gray-900 dark:text-gray-100">
                  设为默认模型
                </Label>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  设为该类型的默认模型（同类型只能有一个默认模型）
                </p>
              </div>
              <Switch
                checked={form.is_default}
                onCheckedChange={(checked) =>
                  setForm({ ...form, is_default: checked })
                }
              />
            </div>
          </div>

          {/* 表单操作按钮 */}
          <div className="flex gap-3 pt-6 border-t border-gray-200 dark:border-gray-700">
            <Button
              type="submit"
              disabled={submitting}
              className="flex items-center gap-2"
            >
              <Save className="h-4 w-4" />
              {submitting ? "创建中..." : "创建模型"}
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={testModel}
              disabled={
                testing || !form.name || !form.provider || !form.base_url
              }
              className="flex items-center gap-2"
            >
              <RefreshCw
                className={`h-4 w-4 ${testing ? "animate-spin" : ""}`}
              />
              {testing ? "测试中..." : "测试模型"}
            </Button>
            <Link
              href="/admin/models"
              className={buttonVariants({ variant: "outline" })}
            >
              取消
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
}
