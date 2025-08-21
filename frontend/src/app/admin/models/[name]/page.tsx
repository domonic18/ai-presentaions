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
import { ArrowLeft, HelpCircle, Loader2, RefreshCw, Save } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

type ModelType = "text" | "image" | "embedding";

interface AIModelOut {
  model_type: ModelType;
  name: string;
  provider: string;
  base_url: string;
  encrypted_api_key?: string;
  description?: string;
  enabled: boolean;
  is_default: boolean;
  temperature?: number;
  max_tokens?: number;
  quality?: string;
  size?: string;
}

interface AIModelUpdate {
  provider?: string;
  base_url?: string;
  api_key?: string;
  description?: string;
  enabled?: boolean;
  is_default?: boolean;
  temperature?: number;
  max_tokens?: number;
  quality?: string;
  size?: string;
}

// 常见提供商列表
const COMMON_PROVIDERS = [
  "OpenAI",
  "Anthropic",
  "Google",
  "Meta",
  "Stability AI",
  "Midjourney",
  "Cohere",
  "Hugging Face",
  "Azure OpenAI",
  "AWS Bedrock",
  "Claude",
  "Gemini",
  "Llama",
  "Mistral",
  "Qwen",
  "Baichuan",
  "Zhipu AI",
  "MiniMax",
  "Moonshot",
  "其他",
];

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

export default function EditModelPage({
  params,
}: {
  params: { name: string };
}) {
  const router = useRouter();
  const { name } = params;
  const [data, setData] = useState<AIModelOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [customProvider, setCustomProvider] = useState("");
  const [customQuality, setCustomQuality] = useState("");
  const [customSize, setCustomSize] = useState("");
  const [showApiKey, setShowApiKey] = useState(false);
  const [newApiKey, setNewApiKey] = useState("");
  const [testing, setTesting] = useState(false);

  const buildJsonHeaders = (): HeadersInit => {
    const token = authClient.getToken();
    const h: Record<string, string> = { "Content-Type": "application/json" };
    if (token) h.Authorization = `Bearer ${token}`;
    return h;
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await fetch(
          `${API_BASE_URL}/api/v1/models/admin/${encodeURIComponent(name)}`,
          {
            headers: buildJsonHeaders(),
          }
        );

        if (res.ok) {
          const modelData = (await res.json()) as AIModelOut;

          // 检查提供商是否在预定义列表中
          if (
            modelData.provider &&
            !COMMON_PROVIDERS.includes(modelData.provider)
          ) {
            // 如果不在预定义列表中，设置为"其他"并保存实际值到customProvider
            setCustomProvider(modelData.provider);
            modelData.provider = "其他";
          }

          setData(modelData);
        } else {
          setError(`获取模型信息失败: ${res.statusText}`);
        }
      } catch (e) {
        setError("获取模型信息失败，请重试");
      } finally {
        setLoading(false);
      }
    };

    void fetchData();
  }, [name]);

  const update = async (e?: React.FormEvent) => {
    // 如果是表单提交事件，阻止默认行为
    if (e) {
      e.preventDefault();
    }

    if (!data) return;

    if (!data.provider || !data.base_url) {
      alert("请填写必填字段");
      return;
    }

    // 处理自定义提供商
    const finalProvider =
      data.provider === "其他" ? customProvider : data.provider;
    if (data.provider === "其他" && !customProvider.trim()) {
      alert("请输入自定义提供商名称");
      return;
    }

    // 处理自定义质量和尺寸
    const finalQuality =
      data.quality === "custom" ? customQuality : data.quality;
    const finalSize = data.size === "custom" ? customSize : data.size;

    // 构建更新数据
    const updateData: AIModelUpdate = {
      provider: finalProvider,
      base_url: data.base_url,
      description: data.description,
      enabled: data.enabled,
      is_default: data.is_default,
      temperature: data.temperature,
      max_tokens: data.max_tokens,
      quality: finalQuality,
      size: finalSize,
    };

    // 只有在用户输入了新API Key时才更新
    if (newApiKey.trim()) {
      updateData.api_key = newApiKey;
    }

    setSaving(true);
    try {
      const res = await fetch(
        `${API_BASE_URL}/api/v1/models/admin/${encodeURIComponent(name)}`,
        {
          method: "PUT",
          headers: buildJsonHeaders(),
          body: JSON.stringify(updateData),
        }
      );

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
        alert(`更新失败: ${errorMessage}`);
      }
    } catch (e) {
      alert("更新失败，请重试");
    } finally {
      setSaving(false);
    }
  };

  const handleProviderChange = (value: string) => {
    setData((prev) => (prev ? { ...prev, provider: value } : null));
    if (value !== "其他") {
      setCustomProvider("");
    }
  };

  const handleQualityChange = (value: string) => {
    setData((prev) => (prev ? { ...prev, quality: value } : null));
    if (value !== "custom") {
      setCustomQuality("");
    }
  };

  const handleSizeChange = (value: string) => {
    setData((prev) => (prev ? { ...prev, size: value } : null));
    if (value !== "custom") {
      setCustomSize("");
    }
  };

  const testModel = async () => {
    if (!data) return;

    setTesting(true);
    try {
      console.log("开始测试模型:", data.name);

      const res = await fetch(
        `${API_BASE_URL}/api/v1/models/admin/${encodeURIComponent(name)}/test`,
        {
          method: "POST",
          headers: buildJsonHeaders(),
        }
      );

      if (res.ok) {
        const result = await res.json();
        alert(
          `模型测试成功！\n\n测试结果：\n${JSON.stringify(result, null, 2)}`
        );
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
      console.error("测试模型时发生错误:", e);
      alert("模型测试失败，请重试");
    } finally {
      setTesting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="flex items-center gap-2">
          <Loader2 className="h-6 w-6 animate-spin" />
          <span>加载中...</span>
        </div>
      </div>
    );
  }

  if ((error ?? null) !== null || !data) {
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
            编辑模型
          </h1>
        </div>
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
          <p className="text-red-800 dark:text-red-200">
            {error ?? "模型不存在或已被删除"}
          </p>
        </div>
      </div>
    );
  }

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
          编辑模型: {data.name}
        </h1>
      </div>

      <div className="grid gap-6">
        {/* 基本信息 */}
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900 dark:text-gray-100 border-b pb-2">
            基本信息
          </h3>
          <form onSubmit={update} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label
                  htmlFor="name"
                  className="text-sm font-medium text-gray-700 dark:text-gray-300"
                >
                  模型名称
                </Label>
                <Input
                  id="name"
                  name="name"
                  value={data.name}
                  disabled
                  className="bg-gray-50 dark:bg-gray-700 text-gray-500 dark:text-gray-400 border-gray-200 dark:border-gray-600"
                />
                <p className="text-xs text-gray-500 dark:text-gray-400">
                  模型名称不可修改
                </p>
              </div>
              <div className="space-y-2">
                <Label
                  htmlFor="provider"
                  className="text-sm font-medium text-gray-700 dark:text-gray-300"
                >
                  提供商 <span className="text-red-500">*</span>
                </Label>
                <Select
                  value={data.provider ?? ""}
                  onValueChange={handleProviderChange}
                >
                  <SelectTrigger className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {COMMON_PROVIDERS.map((provider) => (
                      <SelectItem key={provider} value={provider}>
                        {provider}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                {data.provider === "其他" && (
                  <Input
                    placeholder="请输入提供商名称"
                    value={customProvider}
                    onChange={(e) => setCustomProvider(e.target.value)}
                    className="mt-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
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
                value={data.base_url ?? ""}
                onChange={(e) => setData({ ...data, base_url: e.target.value })}
                placeholder="如: https://api.openai.com/v1, https://api.anthropic.com"
                className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                required
              />
            </div>

            <div className="space-y-2">
              <Label
                htmlFor="api_key"
                className="text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                API Key
              </Label>
              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() => setShowApiKey(!showApiKey)}
                  >
                    {showApiKey ? "隐藏" : "编辑"} API Key
                  </Button>
                  {data.encrypted_api_key && (
                    <span className="text-sm text-gray-500 dark:text-gray-400">
                      (已设置)
                    </span>
                  )}
                </div>
                {showApiKey && (
                  <Input
                    id="api_key"
                    name="api_key"
                    type="password"
                    value={newApiKey}
                    onChange={(e) => setNewApiKey(e.target.value)}
                    placeholder="输入新的API Key，留空则不修改"
                    className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                    autoComplete="new-password"
                  />
                )}
              </div>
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
                value={data.description ?? ""}
                onChange={(e) =>
                  setData({ ...data, description: e.target.value })
                }
                placeholder="模型的详细描述和用途说明"
                rows={3}
                maxLength={200}
                className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
              />
              <p className="text-xs text-gray-500 dark:text-gray-400">
                {data.description?.length ?? 0}/200 字符
              </p>
            </div>

            {/* 模型特定参数 */}
            {data.model_type === "text" && (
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
                      value={data.temperature ?? 0.3}
                      onChange={(e) => {
                        const parsed = parseFloat(e.target.value);
                        const nextValue = Number.isNaN(parsed) ? 0.3 : parsed;
                        setData({
                          ...data,
                          temperature: nextValue,
                        });
                      }}
                      className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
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
                      value={data.max_tokens ?? 8192}
                      onChange={(e) => {
                        const parsed = parseInt(e.target.value, 10);
                        const nextValue = Number.isNaN(parsed) ? 8192 : parsed;
                        setData({
                          ...data,
                          max_tokens: nextValue,
                        });
                      }}
                      className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                    />
                    <p className="text-xs text-gray-500 dark:text-gray-400">
                      单次请求的最大 token 数量
                    </p>
                  </div>
                </div>
              </div>
            )}

            {data.model_type === "image" && (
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
                      value={data.quality ?? "standard"}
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
                    {data.quality === "custom" && (
                      <Input
                        placeholder="请输入自定义质量参数"
                        value={customQuality}
                        onChange={(e) => setCustomQuality(e.target.value)}
                        className="mt-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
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
                      value={data.size ?? "1024x1024"}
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
                    {data.size === "custom" && (
                      <Input
                        placeholder="请输入自定义尺寸，如: 1920x1080"
                        value={customSize}
                        onChange={(e) => setCustomSize(e.target.value)}
                        className="mt-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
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
                  checked={data.enabled}
                  onCheckedChange={(checked) =>
                    setData({ ...data, enabled: checked })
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
                  checked={data.is_default}
                  onCheckedChange={(checked) =>
                    setData({ ...data, is_default: checked })
                  }
                />
              </div>
            </div>

            {/* 表单操作按钮 */}
            <div className="flex gap-3 pt-6 border-t border-gray-200 dark:border-gray-700">
              <Button
                type="submit"
                disabled={saving}
                className="flex items-center gap-2"
              >
                <Save className="h-4 w-4" />
                {saving ? "保存中..." : "保存更改"}
              </Button>
              <Button
                type="button"
                variant="outline"
                onClick={testModel}
                disabled={
                  testing || !data?.name || !data?.provider || !data?.base_url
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
    </div>
  );
}
