/**
 * 认证保护组件 - 保护需要登录的页面
 */

"use client";

import { useAuthStore } from "@/lib/auth/auth-store";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

interface AuthGuardProps {
  children: React.ReactNode;
  fallback?: React.ReactNode;
}

export function AuthGuard({ children, fallback }: AuthGuardProps) {
  const router = useRouter();
  const { isAuthenticated, isLoading, getCurrentUser } = useAuthStore();
  const [isInitialized, setIsInitialized] = useState(false);

  useEffect(() => {
    const initAuth = async () => {
      try {
        if (!isAuthenticated) {
          await getCurrentUser();
        }
      } catch (error) {
        // 认证失败，重定向到登录页
        router.push("/login");
      } finally {
        setIsInitialized(true);
      }
    };

    initAuth();
  }, [isAuthenticated, getCurrentUser, router]);

  // 显示加载状态
  if (!isInitialized || isLoading) {
    return (
      fallback || (
        <div className="min-h-screen flex items-center justify-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      )
    );
  }

  // 未认证时重定向到登录页
  if (!isAuthenticated) {
    router.push("/login");
    return null;
  }

  return <>{children}</>;
}

/**
 * 高阶组件：为页面添加认证保护
 */
export function withAuth<P extends object>(Component: React.ComponentType<P>) {
  return function AuthenticatedComponent(props: P) {
    return (
      <AuthGuard>
        <Component {...props} />
      </AuthGuard>
    );
  };
}
