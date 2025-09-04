"use client";

import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";

interface SlideSkeletonProps {
  className?: string;
  showHeader?: boolean;
  showContent?: boolean;
  showImage?: boolean;
  showBullets?: boolean;
}

export function SlideSkeleton({
  className,
  showHeader = true,
  showContent = true,
  showImage = true,
  showBullets = true,
}: SlideSkeletonProps) {
  return (
    <div
      className={cn(
        "h-[400px] w-full rounded-lg border bg-card p-6 shadow-sm",
        className
      )}
    >
      <div className="flex h-full flex-col space-y-4">
        {showHeader && (
          <div className="space-y-2">
            <Skeleton className="h-8 w-3/4" />
            <Skeleton className="h-4 w-1/2" />
          </div>
        )}

        {showContent && (
          <div className="flex-1 space-y-3">
            {showBullets && (
              <>
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-5/6" />
                <Skeleton className="h-4 w-4/5" />
                <Skeleton className="h-4 w-3/4" />
              </>
            )}
            {!showBullets && (
              <>
                <Skeleton className="h-6 w-full" />
                <Skeleton className="h-6 w-11/12" />
                <Skeleton className="h-6 w-10/12" />
              </>
            )}
          </div>
        )}

        {showImage && (
          <div className="flex justify-center">
            <Skeleton className="h-32 w-48 rounded-md" />
          </div>
        )}

        <div className="flex justify-between">
          <Skeleton className="h-4 w-20" />
          <Skeleton className="h-4 w-16" />
        </div>
      </div>
    </div>
  );
}

export function SlideSkeletonGrid({ count = 8 }: { count?: number }) {
  return (
    <div className="space-y-6">
      {Array.from({ length: count }, (_, index) => (
        <SlideSkeleton
          key={index}
          showHeader={index % 3 !== 0}
          showImage={index % 4 === 0}
          showBullets={index % 2 === 0}
        />
      ))}
    </div>
  );
}