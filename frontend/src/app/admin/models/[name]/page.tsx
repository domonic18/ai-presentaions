"use client";

import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Textarea } from "@/components/ui/textarea";
import { API_BASE_URL } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";
import { ArrowLeft, Loader2, Save } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

type ModelType = "text" | "image" | "embedding";

interface AIModelOut {
  id: string;
  model_type: ModelType;
  name: string;
  provider: string;
  base_url: string;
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

export default function EditModelPage() {
  const params = useParams();
  const router = useRouter();
  const name = decodeURIComponent(params.name as string);
  const [data, setData] = useState<AIModelOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const buildJsonHeaders = (): HeadersInit => {
    const token = authClient.getToken();
    const h: Record<string, string> = { "Content-Type": "application/json" };
    if (token) h.Authorization = `Bearer ${token}`;
    return h;
  };

  const fetchModel = async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/models/admin`, {
        headers: buildJsonHeaders(),
      });

      if (!res.ok) {
        throw new Error(`加载失败: ${res.status}`);
      }

      const list = (await res.json()) as AIModelOut[];
      const found = list.find((m) => m.name === name) ?? null;

      if (!found) {
        setError("模型不存在");
        return;
      }

      setData(found);
    } catch (e) {
      setError(e instanceof Error ? e.message : "加载失败");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void fetchModel();
  }, [name]);

  const update = async () => {
    if (!data) return;

    if (!data.provider || !data.base_url) {
      alert("请填写必填字段");
      return;
    }

    setSaving(true);
    try {
      const res = await fetch(
        `${API_BASE_URL}/api/v1/models/admin/${encodeURIComponent(name)}`,
        {
          method: "PUT",
          headers: buildJsonHeaders(),
          body: JSON.stringify(data),
        }
      );

      if (res.ok) {
        router.push("/admin/models");
      } else {
        const errorData = await res.json();
        const errorMessage =
          typeof errorData === "object" &&
          errorData !== null &&
          "detail" in errorData
            ? String(errorData.detail)
            : res.statusText;
        alert(`更新失败: ${errorMessage}`);
      }
    } catch (e) {
      alert("更新失败，请重试");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loader2 className="h-8 w-8 animate-spin text-gray-500" />
        <span className="ml-2 text-gray-600 dark:text-gray-400">加载中...</span>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-4xl p-6">
        <div className="text-center py-12">
          <div className="text-red-600 dark:text-red-400 mb-4">
            {error ?? "模型不存在"}
          </div>
          <Link
            href="/admin/models"
            className={buttonVariants({ variant: "outline" })}
          >
            返回模型列表
          </Link>
        </div>
      </div>
    );
  }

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
          编辑模型：{data.name}
        </h1>
      </div>

      <div className="grid gap-6">
        {/* 模型类型显示 */}
        <div className="space-y-4">
          <Label className="text-base font-medium text-gray-900 dark:text-gray-100">
            模型类型
          </Label>
          <div className="p-4 rounded-lg border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800">
            <div className="font-medium text-gray-900 dark:text-gray-100">
              {MODEL_TYPE_LABELS[data.model_type]}
            </div>
            <div className="text-sm text-gray-600 dark:text-gray-400 mt-1">
              类型不可修改
            </div>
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
                模型名称
              </Label>
              <Input
                id="name"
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
              <Input
                id="provider"
                value={data.provider ?? ""}
                onChange={(e) => setData({ ...data, provider: e.target.value })}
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
              value={data.base_url ?? ""}
              onChange={(e) => setData({ ...data, base_url: e.target.value })}
              placeholder="如: https://api.openai.com/v1, https://api.anthropic.com"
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
              value={data.description ?? ""}
              onChange={(e) =>
                setData({ ...data, description: e.target.value })
              }
              placeholder="模型的详细描述和用途说明"
              rows={3}
              className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
            />
          </div>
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
                  type="number"
                  step="0.1"
                  min="0"
                  max="2"
                  value={data.temperature ?? 0.3}
                  onChange={(e) =>
                    setData({ ...data, temperature: Number(e.target.value) })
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
                  value={data.max_tokens ?? 8192}
                  onChange={(e) =>
                    setData({ ...data, max_tokens: Number(e.target.value) })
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
                <Input
                  id="quality"
                  value={data.quality ?? "standard"}
                  onChange={(e) =>
                    setData({ ...data, quality: e.target.value })
                  }
                  placeholder="standard, hd"
                  className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                />
              </div>
              <div className="space-y-2">
                <Label
                  htmlFor="size"
                  className="text-sm font-medium text-gray-700 dark:text-gray-300"
                >
                  Size
                </Label>
                <Input
                  id="size"
                  value={data.size ?? "1024x1024"}
                  onChange={(e) => setData({ ...data, size: e.target.value })}
                  placeholder="如: 1024x1024, 1792x1024"
                  className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border-gray-300 dark:border-gray-600"
                />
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
      </div>

      <div className="flex gap-3 pt-6 border-t border-gray-200 dark:border-gray-700">
        <Button
          onClick={update}
          disabled={saving}
          className="flex items-center gap-2"
        >
          <Save className="h-4 w-4" />
          {saving ? "保存中..." : "保存更改"}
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
