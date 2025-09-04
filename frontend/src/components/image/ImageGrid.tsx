"use client";

import { ImageItem } from "@/types/image";
import { Button } from "@/components/ui/button";
import { Check, Download, Eye, ImageIcon } from "lucide-react";
import { useState } from "react";

interface ImageGridProps {
  images: ImageItem[];
  selectedImages: string[];
  onSelectImage: (imageId: string) => void;
  onPreviewImage: (image: ImageItem) => void;
  onDownloadImage: (image: ImageItem) => void;
  showActions?: boolean;
  className?: string;
}

export function ImageGrid({
  images,
  selectedImages,
  onSelectImage,
  onPreviewImage,
  onDownloadImage,
  showActions = true,
  className = ""
}: ImageGridProps) {
  const formatFileSize = (bytes?: number) => {
    if (!bytes) return 'Unknown';
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / 1048576).toFixed(1) + ' MB';
  };

  return (
    <div className={`grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-3 auto-rows-[120px] ${className}`}>
      {images.map((image) => (
        <div
          key={image.id}
          className={`relative group border-2 rounded-lg overflow-hidden cursor-pointer transition-all hover:shadow-lg ${
            selectedImages.includes(image.id) 
              ? 'ring-4 ring-primary border-primary shadow-xl scale-[1.02]' 
              : 'border-muted hover:border-primary/30'
          }`}
          onClick={() => onSelectImage(image.id)}
        >
          <div className="aspect-square bg-muted flex items-center justify-center">
            {image.image_url ? (
              <img
                src={image.image_url}
                alt={image.prompt || "图片"}
                className="w-full h-full object-cover"
                onError={(e) => {
                  const target = e.target as HTMLImageElement;
                  target.style.display = 'none';
                }}
              />
            ) : (
              <ImageIcon className="h-8 w-8 text-muted-foreground" />
            )}
          </div>
          
          {/* Selection indicator */}
          <div className="absolute top-2 left-2">
            <div className={`w-6 h-6 rounded-full border-2 border-white shadow-lg transition-all flex items-center justify-center ${
              selectedImages.includes(image.id) 
                ? 'bg-primary ring-2 ring-primary-foreground/50' 
                : 'bg-background/90 backdrop-blur-sm border-background/50'
            }`}>
              {selectedImages.includes(image.id) && (
                <Check className="h-4 w-4 text-primary-foreground font-bold" />
              )}
            </div>
          </div>

          {/* Image info overlay */}
          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/60 to-transparent p-3">
            <p className="text-white text-xs line-clamp-2 mb-1">
              {image.prompt || "无描述"}
            </p>
            <div className="flex items-center justify-between text-xs text-white/80">
              <span className="text-xs px-2 py-1 rounded bg-black/30 text-white/90 border border-white/20">
                {image.source_type === "uploaded" ? "上传" : "生成"}
              </span>
              <span>{formatFileSize(image.file_size)}</span>
            </div>
          </div>

          {/* Action buttons */}
          {showActions && (
            <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
              <div className="flex gap-1">
                <Button
                  size="sm"
                  variant="secondary"
                  className="h-7 w-7 p-0"
                  onClick={(e) => {
                    e.stopPropagation();
                    onPreviewImage(image);
                  }}
                >
                  <Eye className="h-3 w-3" />
                </Button>
                <Button
                  size="sm"
                  variant="secondary"
                  className="h-7 w-7 p-0"
                  onClick={(e) => {
                    e.stopPropagation();
                    onDownloadImage(image);
                  }}
                >
                  <Download className="h-3 w-3" />
                </Button>
              </div>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}