"use client";

import { Button, buttonVariants } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { API_BASE_URL } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";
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

export default function ModelsAdminPage() {
  const [models, setModels] = useState<AIModelOut[]>([]);
  const [filterType, setFilterType] = useState<ModelType | "all">("all");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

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
      const qs = filterType === "all" ? "" : `?model_type=${filterType}`;
      const res = await fetch(`${API_BASE_URL}/api/v1/models/admin${qs}`, {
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

  useEffect(() => {
    void fetchModels();
  }, [filterType]);

  return (
    <div className="mx-auto max-w-5xl p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">模型配置管理</h1>
        <Button
          onClick={fetchModels}
          variant={loading ? "outlineLoading" : "default"}
          disabled={loading}
        >
          刷新
        </Button>
      </div>

      {error && (
        <div className="rounded-md border border-red-300 bg-red-50 p-3 text-sm text-red-800">
          {error}
        </div>
      )}

      <div className="flex items-center gap-4">
        <Select
          value={filterType}
          onValueChange={(v: string) => {
            if (
              v === "all" ||
              v === "text" ||
              v === "image" ||
              v === "embedding"
            ) {
              setFilterType(v);
            }
          }}
        >
          <SelectTrigger className="w-40">
            <SelectValue placeholder="筛选类型" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">全部</SelectItem>
            <SelectItem value="text">文本模型</SelectItem>
            <SelectItem value="image">图像模型</SelectItem>
            <SelectItem value="embedding">向量模型</SelectItem>
          </SelectContent>
        </Select>

        <Link
          href="/admin/models/new"
          className={buttonVariants({ variant: "default" })}
        >
          新增模型
        </Link>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {Array.isArray(models) &&
          models.map((m) => (
            <div key={m.id} className="rounded-md border p-4">
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <div className="text-sm text-gray-600">
                    {m.model_type} / {m.provider}
                  </div>
                  <div className="text-base font-medium text-gray-900">
                    {m.name}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Link
                    href={`/admin/models/${encodeURIComponent(m.name)}`}
                    className={buttonVariants({ variant: "secondary" })}
                  >
                    编辑
                  </Link>
                </div>
              </div>
              <div className="mt-2 text-sm text-gray-600">{m.description}</div>
              <div className="mt-2 text-xs text-gray-500">{m.base_url}</div>
            </div>
          ))}
        {!loading && !error && Array.isArray(models) && models.length === 0 && (
          <div className="rounded-md border p-4 text-sm text-muted-foreground">
            暂无数据
          </div>
        )}
      </div>
    </div>
  );
}
