"use client";

import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { API_BASE_URL } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";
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

export default function EditModelPage() {
  const params = useParams();
  const router = useRouter();
  const name = decodeURIComponent(params.name as string);
  const [data, setData] = useState<AIModelOut | null>(null);

  const buildJsonHeaders = (): HeadersInit => {
    const token = authClient.getToken();
    const h: Record<string, string> = { "Content-Type": "application/json" };
    if (token) h.Authorization = `Bearer ${token}`;
    return h;
  };

  const fetchModel = async () => {
    const res = await fetch(`${API_BASE_URL}/api/v1/models/admin?model_type=`, {
      headers: buildJsonHeaders(),
    });
    const list = (await res.json()) as AIModelOut[];
    const found = list.find((m) => m.name === name) ?? null;
    setData(found);
  };

  useEffect(() => {
    void fetchModel();
  }, [name]);

  const update = async () => {
    await fetch(
      `${API_BASE_URL}/api/v1/models/admin/${encodeURIComponent(name)}`,
      {
        method: "PUT",
        headers: buildJsonHeaders(),
        body: JSON.stringify(data ?? {}),
      }
    );
    router.push("/admin/models");
  };

  if (!data) return <div className="p-6">加载中…</div>;

  return (
    <div className="mx-auto max-w-3xl p-6 space-y-4">
      <h1 className="text-xl font-semibold">编辑模型：{name}</h1>
      <div className="grid gap-4">
        <div>
          <label className="block text-sm text-gray-800 mb-1">Provider</label>
          <Input
            value={data.provider ?? ""}
            onChange={(e) => setData({ ...data, provider: e.target.value })}
          />
        </div>
        <div>
          <label className="block text-sm text-gray-800 mb-1">Base URL</label>
          <Input
            value={data.base_url ?? ""}
            onChange={(e) => setData({ ...data, base_url: e.target.value })}
          />
        </div>
        <div>
          <label className="block text-sm text-gray-800 mb-1">描述</label>
          <Textarea
            value={data.description ?? ""}
            onChange={(e) => setData({ ...data, description: e.target.value })}
          />
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-gray-800 mb-1">
              temperature
            </label>
            <Input
              type="number"
              value={data.temperature ?? ""}
              onChange={(e) =>
                setData({ ...data, temperature: Number(e.target.value) })
              }
            />
          </div>
          <div>
            <label className="block text-sm text-gray-800 mb-1">
              max_tokens
            </label>
            <Input
              type="number"
              value={data.max_tokens ?? ""}
              onChange={(e) =>
                setData({ ...data, max_tokens: Number(e.target.value) })
              }
            />
          </div>
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-gray-800 mb-1">quality</label>
            <Input
              value={data.quality ?? ""}
              onChange={(e) => setData({ ...data, quality: e.target.value })}
            />
          </div>
          <div>
            <label className="block text-sm text-gray-800 mb-1">size</label>
            <Input
              value={data.size ?? ""}
              onChange={(e) => setData({ ...data, size: e.target.value })}
            />
          </div>
        </div>
      </div>

      <div className="flex gap-3">
        <Button onClick={update}>保存</Button>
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
