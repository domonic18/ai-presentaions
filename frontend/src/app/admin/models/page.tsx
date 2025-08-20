"use client";

import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { API_BASE_URL } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";
import { Copy, Edit, Plus, RefreshCw, Trash2 } from "lucide-react";
import Link from "next/link";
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

const MODEL_TYPE_COLORS: Record<ModelType, string> = {
  text: "bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200",
  image: "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200",
  embedding:
    "bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200",
};

export default function ModelsAdminPage() {
  const [models, setModels] = useState<AIModelOut[]>([]);
  const [activeTab, setActiveTab] = useState<ModelType | "all">("all");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  // 构造 Headers，避免联合类型导致的 TS 报错
  const buildAuthHeaders = (): HeadersInit => {
    const token = authClient.getToken();
    const h: Record<string, string> = {};
    if (token) h.Authorization = `Bearer ${token}`;
    return h;
  };

  const fetchModels = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/models/admin`, {
        headers: buildAuthHeaders(),
      });
      if (!res.ok) {
        let detail = `加载失败: ${res.status}`;
        try {
          const j = (await res.json()) as { detail?: string };
          if (j?.detail) detail = j.detail;
        } catch {}
        setError(detail);
        setModels([]);
        return;
      }
      const data = (await res.json()) as unknown;
      setModels(Array.isArray(data) ? (data as AIModelOut[]) : []);
    } catch (e) {
      setError(e instanceof Error ? e.message : "加载失败");
      setModels([]);
    } finally {
      setLoading(false);
    }
  };

  const deleteModel = async (modelId: string, modelName: string) => {
    if (!confirm(`确定要删除模型 "${modelName}" 吗？此操作不可恢复。`)) {
      return;
    }

    setDeletingId(modelId);
    try {
      const res = await fetch(
        `${API_BASE_URL}/api/v1/models/admin/${encodeURIComponent(modelName)}`,
        {
          method: "DELETE",
          headers: buildAuthHeaders(),
        }
      );

      if (res.ok) {
        await fetchModels(); // 重新加载列表
      } else {
        let detail = `删除失败: ${res.status}`;
        try {
          const j = (await res.json()) as { detail?: string };
          if (j?.detail) detail = j.detail;
        } catch {}
        alert(detail);
      }
    } catch (e) {
      alert(`删除失败: ${e instanceof Error ? e.message : "未知错误"}`);
    } finally {
      setDeletingId(null);
    }
  };

  const copyModel = (model: AIModelOut) => {
    // 将模型数据存储到localStorage，供新增页面使用
    const modelData = {
      model_type: model.model_type,
      provider: model.provider,
      base_url: model.base_url,
      description: model.description,
      enabled: model.enabled,
      is_default: false, // 复制的模型不设为默认
      temperature: model.temperature,
      max_tokens: model.max_tokens,
      quality: model.quality,
      size: model.size,
    };

    localStorage.setItem("copiedModel", JSON.stringify(modelData));

    // 跳转到新增页面
    window.location.href = "/admin/models/new?copied=true";
  };

  useEffect(() => {
    void fetchModels();
  }, []);

  const filteredModels =
    activeTab === "all"
      ? models
      : models.filter((m) => m.model_type === activeTab);

  const tabs = [
    { id: "all", label: "全部", count: models.length },
    {
      id: "text",
      label: "文本模型",
      count: models.filter((m) => m.model_type === "text").length,
    },
    {
      id: "image",
      label: "图像模型",
      count: models.filter((m) => m.model_type === "image").length,
    },
    {
      id: "embedding",
      label: "向量模型",
      count: models.filter((m) => m.model_type === "embedding").length,
    },
  ];

  return (
    <div className="mx-auto max-w-6xl p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
          模型配置管理
        </h1>
        <div className="flex items-center gap-3">
          <Button
            onClick={fetchModels}
            variant="outline"
            disabled={loading}
            className="flex items-center gap-2"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
            刷新
          </Button>
          <Link
            href="/admin/models/new"
            className={buttonVariants({ variant: "default" })}
          >
            <Plus className="h-4 w-4 mr-2" />
            新增模型
          </Link>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 dark:border-red-800 dark:bg-red-900/20 p-4 text-sm text-red-800 dark:text-red-200">
          {error}
        </div>
      )}

      {/* 标签页导航 */}
      <div className="border-b border-gray-200 dark:border-gray-700">
        <nav className="-mb-px flex space-x-8">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as ModelType | "all")}
              className={`py-2 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === tab.id
                  ? "border-blue-500 text-blue-600 dark:text-blue-400"
                  : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300 dark:text-gray-400 dark:hover:text-gray-300"
              }`}
            >
              {tab.label}
              <span className="ml-2 inline-flex items-center rounded-full bg-gray-100 px-2.5 py-0.5 text-xs font-medium text-gray-800 dark:bg-gray-700 dark:text-gray-200">
                {tab.count}
              </span>
            </button>
          ))}
        </nav>
      </div>

      {/* 模型列表 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {filteredModels.map((model) => (
          <div
            key={model.id}
            className="rounded-lg border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 hover:shadow-md transition-shadow"
          >
            <div className="flex items-start justify-between mb-4">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-2">
                  <Badge
                    variant="secondary"
                    className={`${MODEL_TYPE_COLORS[model.model_type]} border-0`}
                  >
                    {MODEL_TYPE_LABELS[model.model_type]}
                  </Badge>
                  {model.is_default && (
                    <Badge variant="outline" className="text-xs">
                      默认
                    </Badge>
                  )}
                  {model.enabled ? (
                    <Badge
                      variant="default"
                      className="bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200 border-0"
                    >
                      启用
                    </Badge>
                  ) : (
                    <Badge variant="outline" className="text-gray-500">
                      禁用
                    </Badge>
                  )}
                </div>
                <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-1">
                  {model.name}
                </h3>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
                  {model.provider}
                </p>
                {model.description && (
                  <p className="text-sm text-gray-600 dark:text-gray-400 mb-3">
                    {model.description}
                  </p>
                )}
                <div className="text-xs text-gray-500 dark:text-gray-400 font-mono bg-gray-50 dark:bg-gray-700 p-2 rounded">
                  {model.base_url}
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between pt-4 border-t border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-2">
                <Link
                  href={`/admin/models/${encodeURIComponent(model.name)}`}
                  className={buttonVariants({ variant: "outline", size: "sm" })}
                >
                  <Edit className="h-4 w-4 mr-2" />
                  编辑
                </Link>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => copyModel(model)}
                  className="text-blue-600 hover:text-blue-700 hover:bg-blue-50 dark:text-blue-400 dark:hover:bg-blue-900/20"
                >
                  <Copy className="h-4 w-4 mr-2" />
                  复制
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => deleteModel(model.id, model.name)}
                  disabled={deletingId === model.id}
                  className="text-red-600 hover:text-red-700 hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-900/20"
                >
                  <Trash2 className="h-4 w-4 mr-2" />
                  {deletingId === model.id ? "删除中..." : "删除"}
                </Button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {!loading && !error && filteredModels.length === 0 && (
        <div className="text-center py-12">
          <div className="text-gray-500 dark:text-gray-400 mb-4">
            {activeTab === "all"
              ? "暂无模型数据"
              : `暂无${MODEL_TYPE_LABELS[activeTab]}`}
          </div>
          <Link
            href="/admin/models/new"
            className={buttonVariants({ variant: "outline" })}
          >
            <Plus className="h-4 w-4 mr-2" />
            添加第一个模型
          </Link>
        </div>
      )}
    </div>
  );
}
