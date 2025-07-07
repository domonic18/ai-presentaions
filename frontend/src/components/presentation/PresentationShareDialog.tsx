"use client";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useToast } from "@/components/ui/use-toast";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Check, Copy, Loader2, Share2, Users } from "lucide-react";
import { useState } from "react";

import {
  sharePresentation,
  unsharePresentation,
} from "@/app/_actions/presentation/presentationActions";

interface PresentationShareDialogProps {
  presentationId: string;
  presentationTitle: string;
  isPublic: boolean;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function PresentationShareDialog({
  presentationId,
  presentationTitle,
  isPublic,
  open,
  onOpenChange,
}: PresentationShareDialogProps) {
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const [copied, setCopied] = useState(false);

  // 构建分享链接
  const shareUrl = `${window.location.origin}/presentation/shared/${presentationId}`;

  const { mutate: shareMutation, isPending: isSharing } = useMutation({
    mutationFn: async () => {
      if (isPublic) {
        const result = await unsharePresentation(presentationId);
        if (!result.success) {
          throw new Error(result.message ?? "取消分享失败");
        }
        return { ...result, action: "unshare" };
      } else {
        const result = await sharePresentation(presentationId);
        if (!result.success) {
          throw new Error(result.message ?? "分享失败");
        }
        return { ...result, action: "share" };
      }
    },
    onSuccess: async (result) => {
      await queryClient.invalidateQueries({
        queryKey: ["presentations-all"],
      });

      toast({
        title: "成功",
        description:
          result.action === "share"
            ? "演示文稿已公开分享"
            : "演示文稿分享已取消",
      });
    },
    onError: (error) => {
      console.error("分享操作失败:", error);
      toast({
        variant: "destructive",
        title: "错误",
        description: error.message || "操作失败，请重试",
      });
    },
  });

  const handleCopyLink = async () => {
    try {
      await navigator.clipboard.writeText(shareUrl);
      setCopied(true);
      toast({
        title: "链接已复制",
        description: "分享链接已复制到剪贴板",
      });

      // 重置复制状态
      setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      console.error("复制链接失败:", error);
      toast({
        variant: "destructive",
        title: "复制失败",
        description: "无法复制链接，请手动复制",
      });
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Share2 className="h-5 w-5" />
            分享演示文稿
          </DialogTitle>
          <DialogDescription>
            {isPublic
              ? "这个演示文稿当前是公开的，任何人都可以通过链接访问。"
              : "公开分享这个演示文稿，让其他人可以通过链接查看。"}
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="title">演示文稿标题</Label>
            <Input
              id="title"
              value={presentationTitle}
              readOnly
              className="text-gray-900 bg-gray-50"
            />
          </div>

          {isPublic && (
            <div className="space-y-2">
              <Label htmlFor="share-link">分享链接</Label>
              <div className="flex gap-2">
                <Input
                  id="share-link"
                  value={shareUrl}
                  readOnly
                  className="text-gray-900 bg-gray-50"
                />
                <Button
                  type="button"
                  variant="outline"
                  size="icon"
                  onClick={handleCopyLink}
                  disabled={copied}
                  className="shrink-0"
                >
                  {copied ? (
                    <Check className="h-4 w-4 text-green-600" />
                  ) : (
                    <Copy className="h-4 w-4" />
                  )}
                </Button>
              </div>
            </div>
          )}

          <div className="flex items-center gap-2 rounded-lg border p-3 bg-blue-50 dark:bg-blue-950/20">
            <Users className="h-4 w-4 text-blue-600 dark:text-blue-400" />
            <div className="text-sm">
              <p className="font-medium text-blue-900 dark:text-blue-100">
                {isPublic ? "当前状态：公开分享" : "当前状态：私有"}
              </p>
              <p className="text-blue-700 dark:text-blue-300">
                {isPublic
                  ? "任何人都可以通过分享链接查看此演示文稿"
                  : "只有您可以查看此演示文稿"}
              </p>
            </div>
          </div>
        </div>

        <DialogFooter className="flex-col gap-2 sm:flex-row">
          <Button
            type="button"
            variant="outline"
            onClick={() => onOpenChange(false)}
            className="w-full sm:w-auto"
          >
            取消
          </Button>
          <Button
            type="button"
            onClick={() => shareMutation()}
            disabled={isSharing}
            className="w-full sm:w-auto"
            variant={isPublic ? "destructive" : "default"}
          >
            {isSharing ? (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            ) : isPublic ? (
              "取消分享"
            ) : (
              "开始分享"
            )}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
