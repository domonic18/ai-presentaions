"use client";

import { useState, useRef } from "react";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ImageIcon, Upload, GalleryVerticalEnd } from "lucide-react";
import { authClient } from "@/lib/auth/auth-client";
import { API_ENDPOINTS } from "@/lib/api-config";
import { toast } from "sonner";
import Image from "next/image";
import { ImageManagementTab } from "@/components/image/ImageManagementTab";

interface ImageUploadResponse {
  success: boolean;
  image_id?: string;
  image_url?: string;
  cos_key?: string;
  message: string;
  error?: string;
}

export interface ImageSelectionModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onImageSelect: (imageUrl: string) => void;
  onUpload?: (files: File[]) => void;
  uploading?: boolean;
}

export function ImageSelectionModal({
  open,
  onOpenChange,
  onImageSelect,
}: ImageSelectionModalProps) {
  const [uploadLoading, setUploadLoading] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadedImageUrl, setUploadedImageUrl] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);


  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files ?? []);
    if (files.length === 0) return;

    // 只处理第一个文件
    const file = files[0];
    if (file) {
      setSelectedFile(file);
      
      // 创建预览URL
      const previewUrl = URL.createObjectURL(file);
      setUploadedImageUrl(previewUrl);
      
      // 清空input以便再次选择相同文件
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    }
  };

  const handleUploadConfirm = async () => {
    if (!selectedFile) return;
    
    try {
      setUploadLoading(true);
      
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(API_ENDPOINTS.IMAGES.UPLOAD, {
        method: "POST",
        headers: authClient.getAuthHeaders(),
        body: formData,
      });

      const data: ImageUploadResponse = await response.json();
      
      if (data.success && data.image_url) {
        // 使用服务器返回的COS URL替换幻灯片图片
        onImageSelect(data.image_url);
        toast.success("图片已成功替换");
        onOpenChange(false);
      } else {
        toast.error(data.message ?? "图片上传失败");
      }
    } catch (error) {
      toast.error("上传失败");
    } finally {
      setUploadLoading(false);
    }
  };

  const handleCancelUpload = () => {
    setSelectedFile(null);
    setUploadedImageUrl(null);
    if (uploadedImageUrl) {
      URL.revokeObjectURL(uploadedImageUrl);
    }
  };

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <>
      <Dialog open={open} onOpenChange={onOpenChange}>
        <DialogContent className="sm:max-w-[75vw] max-w-[800px] max-h-[98vh] h-auto overflow-hidden flex flex-col">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <ImageIcon className="h-5 w-5" />
              选择图片
            </DialogTitle>
          </DialogHeader>

          <Tabs defaultValue="upload" className="mt-4">
            <TabsList className="grid w-full grid-cols-2">
              <TabsTrigger value="upload" className="flex items-center gap-2">
                <Upload className="h-4 w-4" />
                上传图片
              </TabsTrigger>
              <TabsTrigger value="management" className="flex items-center gap-2">
                <GalleryVerticalEnd className="h-4 w-4" />
                图片管理
              </TabsTrigger>
            </TabsList>

            <TabsContent value="upload" className="mt-4">
              <div className="space-y-4">
                {uploadedImageUrl ? (
                  <div className="space-y-4">
                    {/* 图片预览 */}
                    <div className="text-center">
                      <p className="text-sm font-medium mb-2">已选择图片</p>
                      <div className="relative h-40 w-full overflow-hidden rounded-lg border">
                        <Image
                          src={uploadedImageUrl}
                          alt="预览图片"
                          fill
                          className="object-contain"
                        />
                      </div>
                      <p className="text-xs text-muted-foreground mt-2">
                        {selectedFile?.name}
                      </p>
                    </div>
                    
                    {/* 确认按钮 */}
                    <div className="flex gap-2">
                      <Button
                        onClick={handleUploadConfirm}
                        disabled={uploadLoading}
                        className="flex-1"
                      >
                        {uploadLoading ? (
                          <>
                            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                            上传中...
                          </>
                        ) : (
                          "确认使用此图片"
                        )}
                      </Button>
                      <Button
                        variant="outline"
                        onClick={handleCancelUpload}
                        disabled={uploadLoading}
                      >
                        重新选择
                      </Button>
                    </div>
                  </div>
                ) : (
                  <>
                    <div className="text-center p-8 border-2 border-dashed rounded-lg cursor-pointer hover:border-primary hover:bg-primary/5 transition-colors"
                         onClick={handleUploadClick}>
                      <Upload className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                      <p className="text-lg font-medium mb-2">上传本地图片</p>
                      <p className="text-sm text-muted-foreground mb-4">
                        支持 JPG、PNG、GIF 等常见图片格式
                      </p>
                      <Button>
                        <Upload className="h-4 w-4 mr-2" />
                        选择图片文件
                      </Button>
                    </div>
                    <p className="text-xs text-muted-foreground text-center">
                      点击上方区域或按钮选择单个图片文件
                    </p>
                  </>
                )}
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={handleFileSelect}
                  disabled={uploadLoading}
                />
              </div>
            </TabsContent>

            <TabsContent value="management" className="mt-4 flex-1 flex flex-col">
              <ImageManagementTab 
                onImageSelect={(imageUrl) => {
                  onImageSelect(imageUrl);
                  toast.success("图片已成功替换");
                  onOpenChange(false);
                }}
                maxHeight="calc(98vh - 160px)"
              />
            </TabsContent>
          </Tabs>
        </DialogContent>
      </Dialog>
    </>
  );
}