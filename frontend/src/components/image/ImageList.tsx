"use client";

import { ImageItem } from "@/types/image";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Check, Download, Eye, ImageIcon } from "lucide-react";

interface ImageListProps {
  images: ImageItem[];
  selectedImages: string[];
  onSelectImage: (imageId: string) => void;
  onPreviewImage: (image: ImageItem) => void;
  onDownloadImage: (image: ImageItem) => void;
  showActions?: boolean;
  className?: string;
}

export function ImageList({
  images,
  selectedImages,
  onSelectImage,
  onPreviewImage,
  onDownloadImage,
  showActions = true,
  className = ""
}: ImageListProps) {
  const formatFileSize = (bytes?: number) => {
    if (!bytes) return 'Unknown';
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / 1048576).toFixed(1) + ' MB';
  };

  return (
    <div className={`space-y-2 ${className}`}>
      {images.map((image) => (
        <div
          key={image.id}
          className={`flex items-center gap-4 p-4 border-2 rounded-xl cursor-pointer transition-all duration-200 hover:bg-muted/60 ${
            selectedImages.includes(image.id) 
              ? 'ring-4 ring-primary border-primary bg-primary/10 shadow-md' 
              : 'border-muted hover:border-primary/30'
          }`}
          onClick={() => onSelectImage(image.id)}
        >
          {/* Selection checkbox */}
          <div className={`w-6 h-6 rounded-full border-2 transition-all flex items-center justify-center ${
            selectedImages.includes(image.id) 
              ? 'bg-primary border-primary ring-2 ring-primary-foreground/50' 
              : 'border-muted-foreground/50 bg-background/80'
          }`}>
            {selectedImages.includes(image.id) && (
              <Check className="h-4 w-4 text-primary-foreground font-bold" />
            )}
          </div>

          {/* Image thumbnail */}
          <div className="w-16 h-16 bg-muted rounded flex items-center justify-center flex-shrink-0">
            {image.image_url ? (
              <img
                src={image.image_url}
                alt={image.prompt || "图片"}
                className="w-full h-full object-cover rounded"
              />
            ) : (
              <ImageIcon className="h-6 w-6 text-muted-foreground" />
            )}
          </div>

          {/* Image info */}
          <div className="flex-1 min-w-0">
            <p className="font-medium truncate">{image.prompt || "无描述"}</p>
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <Badge variant="outline" className="text-xs">
                {image.model_name || "未知模型"}
              </Badge>
              <span>•</span>
              <span>{image.source_type === "uploaded" ? "用户上传" : "AI生成"}</span>
              <span>•</span>
              <span>{formatFileSize(image.file_size)}</span>
              <span>•</span>
              <span>{new Date(image.created_at).toLocaleDateString()}</span>
            </div>
          </div>

          {/* Action buttons */}
          {showActions && (
            <div className="flex items-center gap-1">
              <Button
                size="sm"
                variant="outline"
                onClick={(e) => {
                  e.stopPropagation();
                  onPreviewImage(image);
                }}
              >
                <Eye className="h-4 w-4" />
              </Button>
              <Button
                size="sm"
                variant="outline"
                onClick={(e) => {
                  e.stopPropagation();
                  onDownloadImage(image);
                }}
              >
                <Download className="h-4 w-4" />
              </Button>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}