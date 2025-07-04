"use client";

import { initializeAuth } from "@/lib/auth/auth-store";
import { useEffect } from "react";

export function ClientAuthInitializer({
  children,
}: {
  children: React.ReactNode;
}) {
  useEffect(() => {
    // 在客户端初始化认证状态
    initializeAuth();
  }, []);

  return <>{children}</>;
}
