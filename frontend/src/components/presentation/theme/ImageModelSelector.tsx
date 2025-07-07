"use client";

import { useQuery } from "@tanstack/react-query";
import { ImageIcon } from "lucide-react";
import { useEffect } from "react";
import { toast } from "sonner";

import { Badge } from "@/components/ui/badge";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";

import { type ImageModelList } from "@/app/_actions/image/generate";
import { getModelsByType } from "@/app/_actions/models/modelActions";
import { usePresentationState } from "@/states/presentation-state";

interface ImageModelSelectorProps {
  shouldShowLabel?: boolean;
}

export function ImageModelSelector({
  shouldShowLabel = true,
}: ImageModelSelectorProps) {
  const { imageModel, setImageModel } = usePresentationState();

  // 获取图像模型列表
  const {
    data: modelsResponse,
    isLoading,
    isError,
    error,
  } = useQuery({
    queryKey: ["models", "image"],
    queryFn: () => getModelsByType("image"),
    staleTime: 5 * 60 * 1000, // 5分钟缓存
    retry: 2,
  });

  const models = modelsResponse?.data ?? [];
  const enabledModels = models.filter((model) => model.enabled);

  // 处理选择变化
  const handleModelChange = (modelName: string) => {
    // 🔍 添加调试信息 - 图像模型选择变化
    console.log("🔍 [DEBUG] ImageModelSelector - 图像模型选择变化");
    console.log("🔍 [DEBUG] 新选择的图像模型:", modelName);
    console.log("🔍 [DEBUG] 之前选择的图像模型:", imageModel);

    setImageModel(modelName as ImageModelList);

    const selectedModel = enabledModels.find(
      (model) => model.name === modelName
    );
    if (selectedModel) {
      console.log("🔍 [DEBUG] 选择的图像模型详情:", {
        name: selectedModel.name,
        description: selectedModel.description,
        provider: selectedModel.provider,
      });
      toast.success(`已切换到图像模型: ${selectedModel.description}`);
    }

    // 🔍 验证状态是否正确更新
    setTimeout(() => {
      const currentState = usePresentationState.getState();
      console.log(
        "🔍 [DEBUG] 状态更新后的imageModel:",
        currentState.imageModel
      );
    }, 100);
  };

  // 如果当前选择的模型不在可用列表中，选择第一个可用模型
  useEffect(() => {
    if (
      enabledModels.length > 0 &&
      !enabledModels.find((model) => model.name === imageModel)
    ) {
      const firstModel = enabledModels[0];
      if (firstModel) {
        setImageModel(firstModel.name as ImageModelList);
      }
    }
  }, [enabledModels, imageModel, setImageModel]);

  // 错误处理
  if (isError) {
    console.error("获取图像模型列表失败:", error ?? "未知错误");
    return (
      <div>
        {shouldShowLabel && (
          <label className="mb-2 block text-sm font-medium text-gray-700 dark:text-gray-300">
            图像模型选择
          </label>
        )}
        <div className="flex items-center space-x-2 rounded-md border border-red-300 bg-red-50 p-3">
          <Badge variant="destructive" className="text-xs">
            错误
          </Badge>
          <span className="text-sm text-red-600">无法加载图像模型列表</span>
        </div>
      </div>
    );
  }

  // 加载状态
  if (isLoading) {
    return (
      <div>
        {shouldShowLabel && (
          <label className="mb-2 block text-sm font-medium text-gray-700 dark:text-gray-300">
            图像模型选择
          </label>
        )}
        <Skeleton className="h-10 w-full rounded-md" />
      </div>
    );
  }

  // 没有可用模型
  if (enabledModels.length === 0) {
    return (
      <div>
        {shouldShowLabel && (
          <label className="mb-2 block text-sm font-medium text-gray-700 dark:text-gray-300">
            图像模型选择
          </label>
        )}
        <div className="flex items-center space-x-2 rounded-md border border-yellow-300 bg-yellow-50 p-3">
          <Badge variant="secondary" className="text-xs">
            无模型
          </Badge>
          <span className="text-sm text-yellow-700">
            暂无可用的图像生成模型
          </span>
        </div>
      </div>
    );
  }

  // 获取当前选中的模型信息
  const currentModel = enabledModels.find((model) => model.name === imageModel);

  return (
    <div>
      {shouldShowLabel && (
        <label className="mb-2 block text-sm font-medium text-gray-700 dark:text-gray-300">
          图像模型选择
        </label>
      )}
      <Select value={imageModel} onValueChange={handleModelChange}>
        <SelectTrigger>
          <SelectValue>
            {currentModel ? (
              <div className="flex items-center gap-2">
                <ImageIcon className="h-4 w-4" />
                <span className="text-gray-900 dark:text-gray-100">
                  {currentModel.description}
                </span>
              </div>
            ) : (
              <span className="text-gray-500">选择图像模型...</span>
            )}
          </SelectValue>
        </SelectTrigger>

        <SelectContent>
          {enabledModels.map((model) => (
            <SelectItem key={model.name} value={model.name}>
              <div className="flex w-full items-center justify-between">
                <div className="flex flex-col">
                  <span className="font-medium text-gray-900 dark:text-gray-100">
                    {model.description}
                  </span>
                  <span className="text-xs text-gray-500 dark:text-gray-400">
                    {model.name}
                  </span>
                </div>
                <Badge
                  variant="outline"
                  className="ml-2 text-xs border-gray-300 text-gray-600 dark:border-gray-600 dark:text-gray-300"
                >
                  {model.provider}
                </Badge>
              </div>
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
