"use client";

import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { API_BASE_URL } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";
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

export default function NewModelPage() {
  const router = useRouter();
  const [form, setForm] = useState<AIModelCreate>({
    model_type: "text",
    enabled: true,
    is_default: false,
  });

  const buildJsonHeaders = (): HeadersInit => {
    const token = authClient.getToken();
    const h: Record<string, string> = { "Content-Type": "application/json" };
    if (token) h.Authorization = `Bearer ${token}`;
    return h;
  };

  const submit = async () => {
    await fetch(`${API_BASE_URL}/api/v1/models/admin`, {
      method: "POST",
      headers: buildJsonHeaders(),
      body: JSON.stringify(form),
    });
    router.push("/admin/models");
  };

  return (
    <div className="mx-auto max-w-3xl p-6 space-y-4">
      <h1 className="text-xl font-semibold">新增模型</h1>
      <div className="grid gap-4">
        <div>
          <label className="block text-sm text-gray-800 mb-1">类型</label>
          <Select
            value={form.model_type}
            onValueChange={(v) =>
              setForm({ ...form, model_type: v as ModelType })
            }
          >
            <SelectTrigger className="w-40">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="text">文本</SelectItem>
              <SelectItem value="image">图像</SelectItem>
              <SelectItem value="embedding">向量</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <div>
          <label className="block text-sm text-gray-800 mb-1">名称</label>
          <Input
            value={form.name ?? ""}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
          />
        </div>

        <div>
          <label className="block text-sm text-gray-800 mb-1">Provider</label>
          <Input
            value={form.provider ?? ""}
            onChange={(e) => setForm({ ...form, provider: e.target.value })}
          />
        </div>

        <div>
          <label className="block text-sm text-gray-800 mb-1">Base URL</label>
          <Input
            value={form.base_url ?? ""}
            onChange={(e) => setForm({ ...form, base_url: e.target.value })}
          />
        </div>

        <div>
          <label className="block text-sm text-gray-800 mb-1">
            API Key（可选）
          </label>
          <Input
            type="password"
            value={form.api_key ?? ""}
            onChange={(e) => setForm({ ...form, api_key: e.target.value })}
          />
        </div>

        <div>
          <label className="block text-sm text-gray-800 mb-1">描述</label>
          <Textarea
            value={form.description ?? ""}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-gray-800 mb-1">
              temperature
            </label>
            <Input
              type="number"
              value={form.temperature ?? ""}
              onChange={(e) =>
                setForm({ ...form, temperature: Number(e.target.value) })
              }
            />
          </div>
          <div>
            <label className="block text-sm text-gray-800 mb-1">
              max_tokens
            </label>
            <Input
              type="number"
              value={form.max_tokens ?? ""}
              onChange={(e) =>
                setForm({ ...form, max_tokens: Number(e.target.value) })
              }
            />
          </div>
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-gray-800 mb-1">quality</label>
            <Input
              value={form.quality ?? ""}
              onChange={(e) => setForm({ ...form, quality: e.target.value })}
            />
          </div>
          <div>
            <label className="block text-sm text-gray-800 mb-1">size</label>
            <Input
              value={form.size ?? ""}
              onChange={(e) => setForm({ ...form, size: e.target.value })}
            />
          </div>
        </div>
      </div>

      <div className="flex gap-3">
        <Button onClick={submit}>创建</Button>
        <Link
          href="/admin/models"
          className={buttonVariants({ variant: "secondary" })}
        >
          返回
        </Link>
      </div>
    </div>
  );
}
