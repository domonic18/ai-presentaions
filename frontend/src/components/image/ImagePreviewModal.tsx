"use client";

import { ImageItem } from "@/types/image";
import { Button } from "@/components/ui/button";
import { Download, ExternalLink, X } from "lucide-react";

interface ImagePreviewModalProps {
  image: ImageItem | null;
  onClose: () => void;
  onDownload: (image: ImageItem) => void;
  className?: string;
}

export function ImagePreviewModal({
  image,
  onClose,
  onDownload,
  className = ""
}: ImagePreviewModalProps) {
  const formatFileSize = (bytes?: number) => {
    if (!bytes) return 'Unknown';
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / 1048576).toFixed(1) + ' MB';
  };

  if (!image) return null;

  return (
    <div className="fixed inset-0 bg-black/90 flex items-center justify-center z-50 p-4" onClick={onClose}>
      <div className="relative max-w-4xl max-h-full" onClick={(e) => e.stopPropagation()}>
        {/* Close button */}
        <button
          className="absolute -top-12 right-0 text-white/80 hover:text-white transition-colors z-10"
          onClick={onClose}
        >
          <X className="h-8 w-8" />
        </button>
        
        {/* Image container */}
        <div className="relative">
          <img
            src={image.image_url}
            alt={image.prompt || "图片预览"}
            className="max-w-full max-h-[80vh] object-contain rounded-lg"
            onError={(e) => {
              const target = e.target as HTMLImageElement;
              target.style.display = 'none';
            }}
          />
          
          {/* Image info */}
          <div className="absolute bottom-4 left-4 right-4 bg-black/60 backdrop-blur-sm rounded-lg p-3 text-white">
            <p className="text-sm font-medium truncate">
              {image.prompt || "无描述"}
            </p>
            <div className="flex items-center justify-between text-xs text-white/80 mt-1">
              <span>{image.model_name || "未知模型"}</span>
              <span>{formatFileSize(image.file_size)}</span>
            </div>
          </div>
        </div>
        
        {/* Action buttons */}
        <div className="flex gap-3 mt-4 justify-center">
          <Button
            variant="secondary"
            size="sm"
            onClick={() => onDownload(image)}
            className="bg-white/10 hover:bg-white/20 text-white border-white/20"
          >
            <Download className="h-4 w-4 mr-2" />
            下载
          </Button>
          <Button
            variant="secondary"
            size="sm"
            onClick={() => window.open(image.image_url, '_blank')}
            className="bg-white/10 hover:bg-white/20 text-white border-white/20"
          >
            <ExternalLink className="h-4 w-4 mr-2" />
            新标签页打开
          </Button>
        </div>
      </div>
    </div>
  );
}