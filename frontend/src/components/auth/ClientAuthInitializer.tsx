"use client";

import { initializeAuth } from "@/lib/auth/auth-store";
import { useEffect, useState } from "react";

export function ClientAuthInitializer({
  children,
}: {
  children: React.ReactNode;
}) {
  const [isInitialized, setIsInitialized] = useState(false);

  useEffect(() => {
    // 确保只在客户端运行
    if (typeof window !== "undefined") {
      try {
        // 在客户端初始化认证状态
        initializeAuth();
      } catch (error) {
        console.error("认证初始化错误:", error);
      } finally {
        setIsInitialized(true);
      }
    }
  }, []);

  // 直接返回子组件，不阻塞渲染
  return <>{children}</>;
}
