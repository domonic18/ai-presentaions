"use client";
import { Button } from "@/components/ui/button";
import { useToast } from "@/components/ui/use-toast";
import { API_ENDPOINTS } from "@/lib/api-config";
import { authClient } from "@/lib/auth/auth-client";
import { cn } from "@/lib/utils";
import { usePresentationState } from "@/states/presentation-state";
import { AlertCircle, CheckCircle, Download, Loader2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { useCallback, useState } from "react";

type ExportStatus = "idle" | "exporting" | "success" | "error";

interface ExportProgress {
  step: string;
  progress: number;
}

interface ExportTaskResponse {
  task_id: string;
  status: string;
  presentation_id: string;
  format: string;
  created_at: string;
}

interface ExportStatusResponse {
  task_id: string;
  status: string;
  progress?: number;
  step?: string;
  result?: {
    file_id?: string;
    file_name?: string;
    file_size?: number;
    presentation_title?: string;
  };
  error?: string;
}

export function ExportButton() {
  const {
    currentPresentationId,
    isGeneratingPresentation,
    isGeneratingOutline,
  } = usePresentationState();
  const { toast } = useToast();
  const t = useTranslations("presentation.buttons");

  const [exportStatus, setExportStatus] = useState<ExportStatus>("idle");
  const [exportProgress, setExportProgress] = useState<ExportProgress>({
    step: "",
    progress: 0,
  });
  const [taskId, setTaskId] = useState<string | null>(null);

  // 检查是否正在生成演示文稿
  const isGenerating = isGeneratingPresentation || isGeneratingOutline;

  // 检查是否可以导出
  const canExport =
    currentPresentationId && !isGenerating && exportStatus === "idle";

  const handleExport = useCallback(async () => {
    if (!currentPresentationId) {
      toast({
        title: "无法导出",
        description: "未找到演示文稿ID",
        variant: "destructive",
      });
      return;
    }

    if (!authClient.isAuthenticated()) {
      toast({
        title: "无法导出",
        description: "用户未登录",
        variant: "destructive",
      });
      return;
    }

    try {
      setExportStatus("exporting");
      setExportProgress({ step: "准备导出...", progress: 0 });

      const headers = {
        "Content-Type": "application/json",
        ...authClient.getAuthHeaders(),
      };

      // 创建导出任务
      const response = await fetch(
        API_ENDPOINTS.PRESENTATIONS.EXPORT(currentPresentationId),
        {
          method: "POST",
          headers,
          body: JSON.stringify({
            format: "pptx",
            options: {},
          }),
        }
      );

      if (!response.ok) {
        throw new Error("创建导出任务失败");
      }

      const taskData: ExportTaskResponse = await response.json();
      setTaskId(taskData.task_id);

      // 开始轮询任务状态
      void pollTaskStatus(taskData.task_id);

      toast({
        title: "开始导出",
        description: "正在生成PPTX文件，请稍候...",
      });
    } catch (error) {
      console.error("导出失败:", error);
      setExportStatus("error");
      toast({
        title: "导出失败",
        description: error instanceof Error ? error.message : "未知错误",
        variant: "destructive",
      });
    }
  }, [currentPresentationId, toast]);

  const pollTaskStatus = useCallback(
    async (taskId: string) => {
      if (!currentPresentationId) return;

      try {
        const headers = {
          "Content-Type": "application/json",
          ...authClient.getAuthHeaders(),
        };

        const response = await fetch(
          API_ENDPOINTS.PRESENTATIONS.EXPORT_STATUS(
            currentPresentationId,
            taskId
          ),
          {
            method: "GET",
            headers,
          }
        );

        if (!response.ok) {
          throw new Error("获取任务状态失败");
        }

        const statusData: ExportStatusResponse = await response.json();

        switch (statusData.status) {
          case "PENDING":
            setExportProgress({ step: "任务队列中...", progress: 5 });
            setTimeout(() => {
              void pollTaskStatus(taskId);
            }, 2000);
            break;

          case "PROGRESS":
            setExportProgress({
              step: statusData.step ?? "处理中...",
              progress: statusData.progress ?? 50,
            });
            setTimeout(() => {
              void pollTaskStatus(taskId);
            }, 1000);
            break;

          case "SUCCESS":
            setExportStatus("success");
            setExportProgress({ step: "导出完成", progress: 100 });

            // 自动下载文件
            if (statusData.result?.file_id) {
              // 获取访问令牌
              const authHeaders = authClient.getAuthHeaders();
              const accessToken = authHeaders.Authorization?.replace(
                "Bearer ",
                ""
              );

              const downloadUrl = API_ENDPOINTS.FILES.DOWNLOAD(
                statusData.result.file_id,
                accessToken
              );

              console.log("🔍 [DEBUG] 下载URL构建信息:", {
                file_id: statusData.result.file_id,
                downloadUrl: downloadUrl.replace(
                  /access_token=[^&]+/,
                  "access_token=***"
                ), // 隐藏token用于日志
                hasToken: !!accessToken,
              });

              window.open(downloadUrl, "_blank");
            } else if (statusData.result?.file_name) {
              // 备用方案：如果没有file_id但有file_name，使用presentation_id作为file_id
              const fileId = currentPresentationId;
              const authHeaders = authClient.getAuthHeaders();
              const accessToken = authHeaders.Authorization?.replace(
                "Bearer ",
                ""
              );

              const downloadUrl = API_ENDPOINTS.FILES.DOWNLOAD(
                fileId,
                accessToken
              );

              console.log("🔍 [DEBUG] 备用下载URL:", {
                file_name: statusData.result.file_name,
                file_id: fileId,
                downloadUrl: downloadUrl.replace(
                  /access_token=[^&]+/,
                  "access_token=***"
                ), // 隐藏token用于日志
                hasToken: !!accessToken,
              });

              window.open(downloadUrl, "_blank");
            }

            toast({
              title: "导出成功",
              description: "PPTX文件已生成，正在下载...",
            });

            // 3秒后重置状态
            setTimeout(() => {
              setExportStatus("idle");
              setExportProgress({ step: "", progress: 0 });
              setTaskId(null);
            }, 3000);
            break;

          case "FAILURE":
            setExportStatus("error");
            setExportProgress({ step: "导出失败", progress: 0 });

            toast({
              title: "导出失败",
              description: statusData.error ?? "未知错误",
              variant: "destructive",
            });

            // 5秒后重置状态
            setTimeout(() => {
              setExportStatus("idle");
              setExportProgress({ step: "", progress: 0 });
              setTaskId(null);
            }, 5000);
            break;

          default:
            setTimeout(() => {
              void pollTaskStatus(taskId);
            }, 2000);
            break;
        }
      } catch (error) {
        console.error("轮询任务状态失败:", error);
        setExportStatus("error");
        toast({
          title: "获取导出状态失败",
          description: error instanceof Error ? error.message : "未知错误",
          variant: "destructive",
        });
      }
    },
    [currentPresentationId, toast]
  );

  const getButtonContent = () => {
    switch (exportStatus) {
      case "exporting":
        return (
          <>
            <Loader2 className="mr-1 h-4 w-4 animate-spin" />
            {exportProgress.step || t("exporting")}
          </>
        );
      case "success":
        return (
          <>
            <CheckCircle className="mr-1 h-4 w-4" />
            {t("exportSuccess")}
          </>
        );
      case "error":
        return (
          <>
            <AlertCircle className="mr-1 h-4 w-4" />
            {t("exportFailed")}
          </>
        );
      default:
        return (
          <>
            <Download className="mr-1 h-4 w-4" />
            {t("export")}
          </>
        );
    }
  };

  const getButtonColor = () => {
    switch (exportStatus) {
      case "exporting":
        return "bg-blue-600 text-white hover:bg-blue-700";
      case "success":
        return "bg-green-600 text-white hover:bg-green-700";
      case "error":
        return "bg-red-600 text-white hover:bg-red-700";
      default:
        return "bg-orange-600 text-white hover:bg-orange-700";
    }
  };

  return (
    <Button
      size="sm"
      className={cn(
        getButtonColor(),
        (!canExport || exportStatus !== "idle") &&
          "cursor-not-allowed opacity-70"
      )}
      onClick={handleExport}
      disabled={!canExport || exportStatus !== "idle"}
      title={
        !currentPresentationId
          ? "未找到演示文稿"
          : isGenerating
            ? "等待生成完成"
            : exportStatus === "exporting"
              ? `${exportProgress.step} (${exportProgress.progress}%)`
              : "导出为PPTX文件"
      }
    >
      {getButtonContent()}
    </Button>
  );
}
