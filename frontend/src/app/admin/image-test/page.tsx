"use client";

import { generateImageDirectAction } from "@/app/_actions/image/generate-direct";
import { getModelsByType } from "@/app/_actions/models/modelActions";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { useQuery } from "@tanstack/react-query";
import {
  AlertCircle,
  CheckCircle,
  Clock,
  Copy,
  Download,
  ExternalLink,
  ImageIcon,
  RefreshCw,
  Trash2,
  Wand2,
} from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";

interface GeneratedImage {
  id: string;
  prompt: string;
  url: string;
  model: string;
  timestamp: Date;
  status: "generating" | "success" | "error";
  error?: string;
}

export default function ImageTestPage() {
  const [prompt, setPrompt] = useState("");
  const [selectedModel, setSelectedModel] = useState<string>("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedImages, setGeneratedImages] = useState<GeneratedImage[]>([]);

  // 获取图像模型列表
  const {
    data: modelsResponse,
    isLoading: modelsLoading,
    isError: modelsError,
    error: modelsErrorDetail,
  } = useQuery({
    queryKey: ["models", "image"],
    queryFn: () => getModelsByType("image"),
    staleTime: 5 * 60 * 1000, // 5分钟缓存
    retry: 2,
  });

  const imageModels = modelsResponse?.data ?? [];
  const enabledImageModels = imageModels.filter((model) => model.enabled);

  // 设置默认模型
  useEffect(() => {
    if (enabledImageModels.length > 0 && !selectedModel) {
      const firstModel = enabledImageModels[0];
      if (firstModel) {
        setSelectedModel(firstModel.name);
      }
    }
  }, [enabledImageModels, selectedModel]);

  // 生成图像
  const handleGenerateImage = async () => {
    if (!prompt.trim()) {
      toast.error("请输入图像描述");
      return;
    }

    if (!selectedModel) {
      toast.error("请选择图像模型");
      return;
    }

    const imageId = Date.now().toString();
    const newImage: GeneratedImage = {
      id: imageId,
      prompt: prompt.trim(),
      url: "",
      model: selectedModel,
      timestamp: new Date(),
      status: "generating",
    };

    setGeneratedImages((prev) => [newImage, ...prev]);
    setIsGenerating(true);

    try {
      console.log("🔍 [DEBUG] 开始生成图像", {
        prompt: prompt.trim(),
        model: selectedModel,
        imageId,
      });

      const result = await generateImageDirectAction(
        prompt.trim(),
        selectedModel as
          | "dall-e-3"
          | "dall-e-2"
          | "midjourney"
          | "stable-diffusion"
      );

      console.log("🔍 [DEBUG] 图像生成结果", result);

      if (result.success && result.image && "url" in result.image) {
        setGeneratedImages((prev) =>
          prev.map((img) =>
            img.id === imageId
              ? {
                  ...img,
                  url: (result.image as { url: string }).url,
                  status: "success",
                }
              : img
          )
        );
        toast.success("图像生成成功！");
      } else {
        setGeneratedImages((prev) =>
          prev.map((img) =>
            img.id === imageId
              ? { ...img, status: "error", error: result.error ?? "生成失败" }
              : img
          )
        );
        toast.error(result.error ?? "图像生成失败");
      }
    } catch (error) {
      console.error("❌ [ERROR] 图像生成错误:", error);
      setGeneratedImages((prev) =>
        prev.map((img) =>
          img.id === imageId
            ? {
                ...img,
                status: "error",
                error: error instanceof Error ? error.message : "生成失败",
              }
            : img
        )
      );
      toast.error("图像生成失败");
    } finally {
      setIsGenerating(false);
    }
  };

  // 复制提示词
  const handleCopyPrompt = async (prompt: string) => {
    try {
      await navigator.clipboard.writeText(prompt);
      toast.success("提示词已复制到剪贴板");
    } catch (error) {
      toast.error("复制失败");
    }
  };

  // 下载图像
  const handleDownloadImage = (url: string, prompt: string) => {
    const link = document.createElement("a");
    link.href = url;
    link.download = `generated-image-${Date.now()}.png`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    toast.success("图像下载已开始");
  };

  // 删除图像
  const handleDeleteImage = (imageId: string) => {
    setGeneratedImages((prev) => prev.filter((img) => img.id !== imageId));
    toast.success("图像已删除");
  };

  // 清空所有图像
  const handleClearAll = () => {
    setGeneratedImages([]);
    toast.success("已清空所有图像");
  };

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">文生图直接测试</h1>
          <p className="text-muted-foreground">直接测试AI模型图像生成能力，不包含COS检索和存储</p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="outline" className="text-xs">
            {enabledImageModels.length} 个可用模型
          </Badge>
          {generatedImages.length > 0 && (
            <Button variant="outline" size="sm" onClick={handleClearAll}>
              <Trash2 className="h-4 w-4 mr-2" />
              清空所有
            </Button>
          )}
        </div>
      </div>

      {/* 图像生成控制面板 */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Wand2 className="h-5 w-5" />
            直接图像生成控制面板
          </CardTitle>
          <CardDescription>输入图像描述，选择模型，直接调用AI模型生成图像（不含COS检索）</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* 模型选择 */}
          <div className="space-y-2">
            <Label htmlFor="model-select">选择图像模型</Label>
            {modelsLoading ? (
              <Skeleton className="h-10 w-full" />
            ) : modelsError ? (
              <Alert>
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>
                  加载模型列表失败: {modelsErrorDetail?.message ?? "未知错误"}
                </AlertDescription>
              </Alert>
            ) : enabledImageModels.length === 0 ? (
              <Alert>
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>暂无可用的图像生成模型</AlertDescription>
              </Alert>
            ) : (
              <Select value={selectedModel} onValueChange={setSelectedModel}>
                <SelectTrigger id="model-select">
                  <SelectValue placeholder="选择图像模型">
                    {selectedModel && (
                      <div className="flex items-center gap-2">
                        <ImageIcon className="h-4 w-4" />
                        <span>
                          {enabledImageModels.find(
                            (m) => m.name === selectedModel
                          )?.description ?? selectedModel}
                        </span>
                      </div>
                    )}
                  </SelectValue>
                </SelectTrigger>
                <SelectContent>
                  {enabledImageModels.map((model) => (
                    <SelectItem key={model.name} value={model.name}>
                      <div className="flex w-full items-center justify-between">
                        <div className="flex flex-col">
                          <span className="font-medium">
                            {model.description}
                          </span>
                          <span className="text-xs text-muted-foreground">
                            {model.name}
                          </span>
                        </div>
                        <Badge variant="outline" className="ml-2 text-xs">
                          {model.provider}
                        </Badge>
                      </div>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}
          </div>

          {/* 提示词输入 */}
          <div className="space-y-2">
            <Label htmlFor="prompt-input">图像描述 (Prompt)</Label>
            <Textarea
              id="prompt-input"
              placeholder="请详细描述您想要生成的图像，例如：一个现代简约的商务演示背景，蓝色渐变，包含几何图形元素..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="min-h-[100px]"
              disabled={isGenerating}
            />
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>{prompt.length} 个字符</span>
              <span>建议: 详细描述风格、颜色、元素等</span>
            </div>
          </div>

          {/* 生成按钮 */}
          <div className="flex items-center gap-4">
            <Button
              onClick={handleGenerateImage}
              disabled={isGenerating || !prompt.trim() || !selectedModel}
              className="flex-1"
            >
              {isGenerating ? (
                <>
                  <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                  生成中...
                </>
              ) : (
                <>
                  <Wand2 className="h-4 w-4 mr-2" />
                  直接生成图像
                </>
              )}
            </Button>

            {/* 预设提示词 */}
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() =>
                  setPrompt(
                    "A modern minimalist business presentation background with blue gradient and geometric elements"
                  )
                }
                disabled={isGenerating}
              >
                商务背景
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() =>
                  setPrompt(
                    "A creative technology-themed illustration with circuits, data visualization, and futuristic elements"
                  )
                }
                disabled={isGenerating}
              >
                科技主题
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() =>
                  setPrompt(
                    "An abstract artistic composition with vibrant colors and flowing shapes for presentation slides"
                  )
                }
                disabled={isGenerating}
              >
                抽象艺术
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* 生成历史 */}
      {generatedImages.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Clock className="h-5 w-5" />
              生成历史
            </CardTitle>
            <CardDescription>
              已生成 {generatedImages.length} 张图像
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {generatedImages.map((image) => (
                <Card key={image.id} className="overflow-hidden">
                  <div className="aspect-square bg-muted flex items-center justify-center relative">
                    {image.status === "generating" && (
                      <div className="flex flex-col items-center gap-2">
                        <RefreshCw className="h-8 w-8 animate-spin text-muted-foreground" />
                        <span className="text-sm text-muted-foreground">
                          生成中...
                        </span>
                      </div>
                    )}

                    {image.status === "success" && image.url && (
                      <>
                        <img
                          src={image.url}
                          alt={image.prompt}
                          className="w-full h-full object-cover"
                        />
                        <div className="absolute top-2 right-2 flex gap-1">
                          <Button
                            variant="secondary"
                            size="icon"
                            className="h-8 w-8 bg-background/80"
                            onClick={() =>
                              handleDownloadImage(image.url, image.prompt)
                            }
                          >
                            <Download className="h-4 w-4" />
                          </Button>
                          <Button
                            variant="secondary"
                            size="icon"
                            className="h-8 w-8 bg-background/80"
                            onClick={() => window.open(image.url, "_blank")}
                          >
                            <ExternalLink className="h-4 w-4" />
                          </Button>
                          <Button
                            variant="secondary"
                            size="icon"
                            className="h-8 w-8 bg-background/80"
                            onClick={() => handleDeleteImage(image.id)}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </>
                    )}

                    {image.status === "error" && (
                      <div className="flex flex-col items-center gap-2 text-center p-4">
                        <AlertCircle className="h-8 w-8 text-red-500" />
                        <span className="text-sm text-red-600">生成失败</span>
                        <span className="text-xs text-muted-foreground">
                          {image.error}
                        </span>
                      </div>
                    )}
                  </div>

                  <CardContent className="p-4">
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Badge variant="outline" className="text-xs">
                          {image.model}
                        </Badge>
                        <div className="flex items-center gap-1">
                          {image.status === "generating" && (
                            <Clock className="h-3 w-3 text-yellow-500" />
                          )}
                          {image.status === "success" && (
                            <CheckCircle className="h-3 w-3 text-green-500" />
                          )}
                          {image.status === "error" && (
                            <AlertCircle className="h-3 w-3 text-red-500" />
                          )}
                        </div>
                      </div>

                      <p className="text-sm text-muted-foreground line-clamp-2">
                        {image.prompt}
                      </p>

                      <div className="flex items-center justify-between text-xs text-muted-foreground">
                        <span>{image.timestamp.toLocaleString()}</span>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleCopyPrompt(image.prompt)}
                          className="h-6 px-2"
                        >
                          <Copy className="h-3 w-3" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* 调试信息 */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">调试信息</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label className="text-sm font-medium">模型配置状态</Label>
                <div className="text-sm space-y-1">
                  <div className="flex justify-between">
                    <span>加载状态:</span>
                    <span
                      className={
                        modelsLoading
                          ? "text-yellow-600"
                          : modelsError
                            ? "text-red-600"
                            : "text-green-600"
                      }
                    >
                      {modelsLoading
                        ? "加载中"
                        : modelsError
                          ? "加载失败"
                          : "已加载"}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span>可用模型数:</span>
                    <span>{enabledImageModels.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>当前选择:</span>
                    <span>{selectedModel || "未选择"}</span>
                  </div>
                </div>
              </div>

              <div className="space-y-2">
                <Label className="text-sm font-medium">生成统计</Label>
                <div className="text-sm space-y-1">
                  <div className="flex justify-between">
                    <span>总生成数:</span>
                    <span>{generatedImages.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>成功数:</span>
                    <span className="text-green-600">
                      {
                        generatedImages.filter(
                          (img) => img.status === "success"
                        ).length
                      }
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span>失败数:</span>
                    <span className="text-red-600">
                      {
                        generatedImages.filter((img) => img.status === "error")
                          .length
                      }
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <Separator />

            <div className="space-y-2">
              <Label className="text-sm font-medium">API端点信息</Label>
              <div className="bg-muted p-3 rounded-md text-sm font-mono">
                <div>模型列表: GET /api/v1/models?model_type=image</div>
                <div>直接图像生成: POST /api/v1/images/generate/direct</div>
                <div className="text-xs text-muted-foreground mt-2">
                  注：使用直接生成端点，跳过COS智能检索流程
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
