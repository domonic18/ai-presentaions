"use client";

import { cn } from "@/lib/utils";

interface ConnectionStatusProps {
  state: 'disconnected' | 'connecting' | 'connected';
  progress?: number;
  className?: string;
}

export function ConnectionStatus({ state, progress, className }: ConnectionStatusProps) {
  const getStatusConfig = () => {
    switch (state) {
      case 'connected':
        // 生成完成且进度100%时不显示状态
        if (progress !== undefined && progress >= 100) {
          return null;
        }
        return {
          text: '', // 不显示文字，用户看进度条即可
          color: 'text-green-600 dark:text-green-400',
          bgColor: 'bg-green-100 dark:bg-green-900/20',
          icon: '🟢', // 使用绿色圆点表示正常连接
        };
      case 'connecting':
        return {
          text: '连接中...',
          color: 'text-yellow-600 dark:text-yellow-400',
          bgColor: 'bg-yellow-100 dark:bg-yellow-900/20',
          icon: '🟡',
        };
      case 'disconnected':
      default:
        // 生成完成后不显示未连接状态
        return null;
    }
  };

  const config = getStatusConfig();

  // 如果配置为null（生成完成或未连接状态），则不显示任何内容
  if (!config) {
    return null;
  }

  return (
    <div className={cn("flex items-center space-x-2 px-3 py-1 rounded-md", config.bgColor, className)}>
      <span className={cn("text-sm font-medium", config.color)}>
        {config.icon}{config.text && ` ${config.text}`}
      </span>
      
      {progress !== undefined && state === 'connected' && (
        <div className="flex items-center space-x-2 ml-4">
          <div className="w-16 h-2 bg-gray-200 dark:bg-gray-700 rounded-full">
            <div 
              className="h-full bg-blue-500 dark:bg-blue-400 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <span className="text-xs text-gray-500 dark:text-gray-400">
            {Math.round(progress)}%
          </span>
        </div>
      )}
      
      {state === 'connecting' && (
        <div className="ml-2">
          <div className="flex space-x-1">
            {[1, 2, 3].map((i) => (
              <div
                key={i}
                className="w-1 h-1 bg-yellow-500 dark:bg-yellow-400 rounded-full animate-bounce"
                style={{ animationDelay: `${i * 0.1}s` }}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

interface StreamProgressProps {
  progress: number;
  totalSlides?: number;
  currentSlide?: number;
  className?: string;
}

export function StreamProgress({ 
  progress, 
  totalSlides, 
  currentSlide, 
  className 
}: StreamProgressProps) {
  return (
    <div className={cn("space-y-2", className)}>
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-gray-700">
          生成进度
        </span>
        <span className="text-sm text-gray-500">
          {Math.round(progress)}%
        </span>
      </div>
      
      <div className="w-full h-2 bg-gray-200 rounded-full">
        <div 
          className="h-full bg-blue-500 rounded-full transition-all duration-300"
          style={{ width: `${progress}%` }}
        />
      </div>
      
      {totalSlides !== undefined && currentSlide !== undefined && (
        <div className="text-xs text-gray-500">
          正在生成第 {currentSlide} / {totalSlides} 张幻灯片
        </div>
      )}
    </div>
  );
}