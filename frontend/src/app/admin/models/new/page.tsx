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
import { ArrowLeft, Save } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

type ModelType = "text" | "image" | "embedding";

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

  const buildJsonHeaders = (): HeadersInit => {
    const token = authClient.getToken();
    const h: Record<string, string> = { "Content-Type": "application/json" };
    if (token) h.Authorization = `Bearer ${token}`;
    return h;
  };

  const submit = async () => {
    if (!form.name || !form.provider || !form.base_url) {
      alert("请填写必填字段");
      return;
    }

    setSubmitting(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/models/admin`, {
        method: "POST",
        headers: buildJsonHeaders(),
        body: JSON.stringify(form),
      });

      if (res.ok) {
        router.push("/admin/models");
      } else {
        const errorData = await res.json();
        alert(`创建失败: ${errorData.detail || res.statusText}`);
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

  return (
    <div className="mx-auto max-w-4xl p-6 space-y-6">
      <div className="flex items-center gap-4 mb-6">
        <Link
          href="/admin/models"
          className={buttonVariants({ variant: "ghost", size: "sm" })}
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
                value={form.name ?? ""}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                placeholder="如: gpt-4, claude-3, stable-diffusion"
                className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
              />
            </div>
            <div className="space-y-2">
              <Label
                htmlFor="provider"
                className="text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                提供商 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="provider"
                value={form.provider ?? ""}
                onChange={(e) => setForm({ ...form, provider: e.target.value })}
                placeholder="如: OpenAI, Anthropic, Stability AI"
                className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
              />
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
              value={form.base_url ?? ""}
              onChange={(e) => setForm({ ...form, base_url: e.target.value })}
              placeholder="如: https://api.openai.com/v1, https://api.anthropic.com"
              className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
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
              type="password"
              value={form.api_key ?? ""}
              onChange={(e) => setForm({ ...form, api_key: e.target.value })}
              placeholder="留空则使用环境变量中的默认密钥"
              className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
            />
          </div>

          <div className="space-y-2">
            <Label
              htmlFor="description"
              className="text-sm font-medium text-gray-700 dark:text-gray-300"
            >
              描述
            </Label>
            <Textarea
              id="description"
              value={form.description ?? ""}
              onChange={(e) =>
                setForm({ ...form, description: e.target.value })
              }
              placeholder="模型的详细描述和用途说明"
              rows={3}
              className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
            />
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
                  type="number"
                  step="0.1"
                  min="0"
                  max="2"
                  value={form.temperature ?? 0.3}
                  onChange={(e) =>
                    setForm({ ...form, temperature: Number(e.target.value) })
                  }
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
                  type="number"
                  min="1"
                  max="100000"
                  value={form.max_tokens ?? 8192}
                  onChange={(e) =>
                    setForm({ ...form, max_tokens: Number(e.target.value) })
                  }
                  className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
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
                  onValueChange={(value) =>
                    setForm({ ...form, quality: value })
                  }
                >
                  <SelectTrigger className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="standard">Standard</SelectItem>
                    <SelectItem value="hd">HD</SelectItem>
                  </SelectContent>
                </Select>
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
                  onValueChange={(value) => setForm({ ...form, size: value })}
                >
                  <SelectTrigger className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="256x256">256x256</SelectItem>
                    <SelectItem value="512x512">512x512</SelectItem>
                    <SelectItem value="1024x1024">1024x1024</SelectItem>
                    <SelectItem value="1792x1024">1792x1024</SelectItem>
                    <SelectItem value="1024x1792">1024x1792</SelectItem>
                  </SelectContent>
                </Select>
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
      </div>

      <div className="flex gap-3 pt-6 border-t border-gray-200 dark:border-gray-700">
        <Button
          onClick={submit}
          disabled={submitting}
          className="flex items-center gap-2"
        >
          <Save className="h-4 w-4" />
          {submitting ? "创建中..." : "创建模型"}
        </Button>
        <Link
          href="/admin/models"
          className={buttonVariants({ variant: "outline" })}
        >
          取消
        </Link>
      </div>
    </div>
  );
}
