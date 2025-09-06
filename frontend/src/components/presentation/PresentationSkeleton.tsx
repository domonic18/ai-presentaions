"use client";

import { cn } from "@/lib/utils";

interface PresentationSkeletonProps {
  slideCount: number;
  className?: string;
}

export function PresentationSkeleton({ slideCount, className }: PresentationSkeletonProps) {
  return (
    <div className={cn("space-y-6", className)}>
      {Array.from({ length: slideCount }, (_, index) => (
        <div
          key={index}
          className="bg-white rounded-lg border border-gray-200 p-6 animate-pulse"
        >
          {/* 标题骨架 */}
          <div className="mb-4">
            <div className="h-8 bg-gray-200 rounded w-3/4 mb-2"></div>
            <div className="h-4 bg-gray-200 rounded w-1/2"></div>
          </div>
          
          {/* 内容骨架 */}
          <div className="space-y-3">
            <div className="h-4 bg-gray-200 rounded"></div>
            <div className="h-4 bg-gray-200 rounded w-5/6"></div>
            <div className="h-4 bg-gray-200 rounded w-4/6"></div>
            <div className="h-4 bg-gray-200 rounded w-3/4"></div>
          </div>
          
          {/* 图片占位骨架 */}
          <div className="mt-4">
            <div className="h-32 bg-gray-200 rounded-lg"></div>
          </div>
          
          {/* 进度指示器 */}
          <div className="mt-4 flex items-center space-x-2">
            <div className="h-2 bg-gray-200 rounded-full flex-1">
              <div 
                className="h-full bg-blue-500 rounded-full transition-all duration-300"
                style={{ width: `${((index + 1) / slideCount) * 100}%` }}
              ></div>
            </div>
            <span className="text-sm text-gray-500">
              {Math.round(((index + 1) / slideCount) * 100)}%
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}

interface SlideSkeletonProps {
  className?: string;
  showProgress?: boolean;
  progress?: number;
}

export function SlideSkeleton({ className, showProgress = false, progress = 0 }: SlideSkeletonProps) {
  return (
    <div className={cn("bg-white rounded-lg border border-gray-200 p-6 animate-pulse", className)}>
      {/* 标题骨架 */}
      <div className="mb-4">
        <div className="h-8 bg-gray-200 rounded w-3/4 mb-2"></div>
        <div className="h-4 bg-gray-200 rounded w-1/2"></div>
      </div>
      
      {/* 内容骨架 */}
      <div className="space-y-3">
        <div className="h-4 bg-gray-200 rounded"></div>
        <div className="h-4 bg-gray-200 rounded w-5/6"></div>
        <div className="h-4 bg-gray-200 rounded w-4/6"></div>
        <div className="h-4 bg-gray-200 rounded w-3/4"></div>
      </div>
      
      {/* 图片占位骨架 */}
      <div className="mt-4">
        <div className="h-32 bg-gray-200 rounded-lg"></div>
      </div>
      
      {/* 进度指示器 */}
      {showProgress && (
        <div className="mt-4 flex items-center space-x-2">
          <div className="h-2 bg-gray-200 rounded-full flex-1">
            <div 
              className="h-full bg-blue-500 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <span className="text-sm text-gray-500">
            {Math.round(progress)}%
          </span>
        </div>
      )}
    </div>
  );
}