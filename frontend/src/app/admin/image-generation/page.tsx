"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { 
  Wand2, 
  Search, 
  RefreshCw, 
  CheckCircle, 
  AlertCircle,
  ImageIcon,
  Play
} from "lucide-react";
import { toast } from "sonner";
import { authClient } from "@/lib/auth/auth-client";
import { API_BASE_URL } from "@/lib/api-config";

interface GenerationStep {
  name: string;
  status: "pending" | "processing" | "completed" | "error";
  message?: string;
  data?: any;
}

interface ApiResponse {
  success: boolean;
  data?: any;
  message?: string;
}

export default function ImageGenerationPage() {
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [steps, setSteps] = useState<GenerationStep[]>([]);
  const [generatedImage, setGeneratedImage] = useState<string | null>(null);

  const workflowSteps: GenerationStep[] = [
    { name: "输入提示词", status: "pending" },
    { name: "智能搜索相似图片", status: "pending" },
    { name: "AI图片生成", status: "pending" },
    { name: "COS存储上传", status: "pending" },
    { name: "数据库记录", status: "pending" },
    { name: "流程完成", status: "pending" }
  ];

  const updateStepStatus = (stepIndex: number, status: GenerationStep["status"], message?: string, data?: any) => {
    setSteps(prev => prev.map((step, index) => 
      index === stepIndex ? { ...step, status, message, data } : step
    ));
  };

  const executeWorkflow = async () => {
    if (!prompt.trim()) {
      toast.error("请输入图片描述");
      return;
    }

    try {
      setLoading(true);
      setSteps(workflowSteps.map(step => ({ ...step })));
      setGeneratedImage(null);

      // 步骤1: 输入提示词（已完成）
      updateStepStatus(0, "completed", "提示词已输入");
      await new Promise(resolve => setTimeout(resolve, 500));

      // 步骤2: 智能搜索
      updateStepStatus(1, "processing", "正在搜索相似图片...");
      const searchResponse = await fetch(`${API_BASE_URL}/api/v1/images/search/`, {
        method: "POST",
        headers: {
          ...authClient.getAuthHeaders(),
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          prompt: prompt.trim(),
          limit: 5,
          match_threshold: 80,
        }),
      });

      const searchData: ApiResponse = await searchResponse.json();
      
      if (searchData.success && searchData.data && searchData.data.length > 0) {
        updateStepStatus(1, "completed", `找到 ${searchData.data.length} 个相似图片`, searchData.data);
        toast.success("找到相似图片，将直接使用现有图片");
        
        // 直接使用搜索到的第一个图片
        const firstResult = searchData.data[0];
        setGeneratedImage(firstResult.cos_url);
        
        // 跳过生成步骤，直接完成
        updateStepStatus(2, "completed", "使用现有图片，跳过生成");
        updateStepStatus(3, "completed", "图片已就绪");
        updateStepStatus(4, "completed", "使用现有记录");
        updateStepStatus(5, "completed", "流程完成（使用现有图片）");
        
        return;
      }
      
      updateStepStatus(1, "completed", "未找到相似图片，需要重新生成");

      // 步骤3: AI图片生成
      updateStepStatus(2, "processing", "调用AI模型生成图片...");
      const generateResponse = await fetch(`${API_BASE_URL}/api/v1/images/generate/`, {
        method: "POST",
        headers: {
          ...authClient.getAuthHeaders(),
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          prompt: prompt.trim(),
          model_name: "dall-e-3",
          size: "1024x1024",
        }),
      });

      const generateData: ApiResponse = await generateResponse.json();
      
      if (generateData.success && generateData.data) {
        updateStepStatus(2, "completed", "图片生成成功", generateData.data);
        
        // 模拟后续步骤
        updateStepStatus(3, "processing", "上传到COS存储...");
        await new Promise(resolve => setTimeout(resolve, 1000));
        updateStepStatus(3, "completed", "COS上传完成");

        updateStepStatus(4, "processing", "保存数据库记录...");
        await new Promise(resolve => setTimeout(resolve, 500));
        updateStepStatus(4, "completed", "数据库记录已保存");

        updateStepStatus(5, "completed", "完整流程执行成功");
        
        if (generateData.data.url) {
          setGeneratedImage(generateData.data.url);
        }
        
        toast.success("图片生成并保存成功");
      } else {
        throw new Error(generateData.message || "图片生成失败");
      }

    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : "流程执行失败";
      
      // 标记所有后续步骤为错误
      const currentStepIndex = steps.findIndex(step => step.status === "processing");
      if (currentStepIndex !== -1) {
        updateStepStatus(currentStepIndex, "error", errorMessage);
        
        // 标记所有后续步骤为pending（未执行）
        for (let i = currentStepIndex + 1; i < steps.length; i++) {
          updateStepStatus(i, "pending");
        }
      }
      
      toast.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const getStepIcon = (status: GenerationStep["status"]) => {
    switch (status) {
      case "completed":
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case "processing":
        return <RefreshCw className="h-4 w-4 text-blue-500 animate-spin" />;
      case "error":
        return <AlertCircle className="h-4 w-4 text-red-500" />;
      default:
        return <div className="h-4 w-4 rounded-full border-2 border-gray-300" />;
    }
  };

  const getStepColor = (status: GenerationStep["status"]) => {
    switch (status) {
      case "completed":
        return "text-green-600 bg-green-50 border-green-200";
      case "processing":
        return "text-blue-600 bg-blue-50 border-blue-200";
      case "error":
        return "text-red-600 bg-red-50 border-red-200";
      default:
        return "text-gray-600 bg-gray-50 border-gray-200";
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">图片生成集成</h1>
        <p className="text-muted-foreground">完整的文生图工作流程测试</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 输入区域 */}
        <Card>
          <CardHeader>
            <CardTitle>生成设置</CardTitle>
            <CardDescription>输入图片描述开始完整流程</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>图片描述</Label>
              <Textarea
                placeholder="详细描述您想要生成的图片，例如：现代简约的办公室场景，有落地窗、植物和简洁的办公桌"
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                className="min-h-[100px]"
              />
            </div>
            
            <Button 
              onClick={executeWorkflow} 
              disabled={loading || !prompt.trim()}
              className="w-full"
            >
              {loading ? (
                <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
              ) : (
                <Play className="h-4 w-4 mr-2" />
              )}
              {loading ? "执行中..." : "开始完整流程"}
            </Button>
            
            <div className="text-sm text-muted-foreground space-y-2">
              <p>✅ 智能搜索优先：先搜索相似图片，避免重复生成</p>
              <p>✅ 完整流程：包含搜索、生成、存储、记录全流程</p>
              <p>✅ 实时进度：可视化每个步骤的执行状态</p>
            </div>
          </CardContent>
        </Card>

        {/* 流程状态 */}
        <Card>
          <CardHeader>
            <CardTitle>工作流程</CardTitle>
            <CardDescription>实时显示每个步骤的执行状态</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {steps.map((step, index) => (
                <div
                  key={index}
                  className={`flex items-center gap-3 p-3 border rounded-lg ${getStepColor(step.status)}`}
                >
                  {getStepIcon(step.status)}
                  <div className="flex-1">
                    <div className="font-medium text-sm">{step.name}</div>
                    {step.message && (
                      <div className="text-xs opacity-75">{step.message}</div>
                    )}
                  </div>
                  {step.data && (
                    <Badge variant="outline" className="text-xs">
                      {Array.isArray(step.data) ? `${step.data.length}项` : "详情"}
                    </Badge>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* 生成结果 */}
      <Card>
        <CardHeader>
          <CardTitle>生成结果</CardTitle>
          <CardDescription>最终生成的图片预览</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="aspect-video bg-muted rounded-lg flex items-center justify-center">
              <div className="text-center">
                <RefreshCw className="h-8 w-8 mx-auto mb-2 animate-spin text-blue-500" />
                <p className="text-sm text-muted-foreground">图片生成中...</p>
              </div>
            </div>
          ) : generatedImage ? (
            <div className="space-y-4">
              <div className="aspect-video bg-muted rounded-lg overflow-hidden">
                <img
                  src={generatedImage}
                  alt="生成的图片"
                  className="w-full h-full object-cover"
                  onError={(e) => {
                    const target = e.target as HTMLImageElement;
                    target.style.display = 'none';
                  }}
                />
              </div>
              <div className="flex items-center justify-between">
                <Badge variant="outline">生成成功</Badge>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => window.open(generatedImage, '_blank')}
                >
                  查看原图
                </Button>
              </div>
            </div>
          ) : (
            <div className="aspect-video bg-muted rounded-lg flex items-center justify-center">
              <div className="text-center">
                <ImageIcon className="h-12 w-12 mx-auto mb-2 text-muted-foreground" />
                <p className="text-muted-foreground">暂无生成结果</p>
                <p className="text-sm mt-1">输入描述并执行流程后显示结果</p>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* 技术说明 */}
      <Card>
        <CardHeader>
          <CardTitle>技术说明</CardTitle>
          <CardDescription>完整工作流程的技术实现</CardDescription>
        </CardHeader>
        <CardContent className="text-sm space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h4 className="font-medium mb-2">智能优先策略</h4>
              <ul className="text-muted-foreground space-y-1">
                <li>• 优先搜索COS中已有的相似图片</li>
                <li>• 避免重复生成，节省AI调用成本</li>
                <li>• 相似度阈值可配置（默认80%）</li>
              </ul>
            </div>
            <div>
              <h4 className="font-medium mb-2">完整技术栈</h4>
              <ul className="text-muted-foreground space-y-1">
                <li>• 前端：Next.js + React + TypeScript</li>
                <li>• 后端：FastAPI + Python</li>
                <li>• 存储：腾讯云COS + 预签名URL</li>
                <li>• 搜索：腾讯云MetaInsight</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}