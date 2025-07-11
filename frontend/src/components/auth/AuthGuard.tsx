/**
 * 认证保护组件 - 保护需要登录的页面
 */

"use client";

import { useAuthStore } from "@/lib/auth/auth-store";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

interface AuthGuardProps {
  children: React.ReactNode;
  fallback?: React.ReactNode;
}

export function AuthGuard({ children, fallback }: AuthGuardProps) {
  const router = useRouter();
  const pathname = usePathname();
  const { isAuthenticated, isLoading, getCurrentUser } = useAuthStore();
  const [isInitialized, setIsInitialized] = useState(false);

  // 获取当前语言
  const getLocale = () => {
    const segments = pathname.split("/");
    return segments[1] && ["en", "zh"].includes(segments[1])
      ? segments[1]
      : "en";
  };

  useEffect(() => {
    const initAuth = async () => {
      try {
        if (!isAuthenticated) {
          await getCurrentUser();
        }
      } catch (error) {
        // 认证失败，重定向到登录页
        const locale = getLocale();
        router.push(`/${locale}/login`);
      } finally {
        setIsInitialized(true);
      }
    };

    void initAuth();
  }, [isAuthenticated, getCurrentUser, router, pathname]);

  // 显示加载状态
  if (!isInitialized || isLoading) {
    return (
      fallback ?? (
        <div className="min-h-screen flex items-center justify-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      )
    );
  }

  // 未认证时重定向到登录页
  if (!isAuthenticated) {
    const locale = getLocale();
    router.push(`/${locale}/login`);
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

/**
 * 管理后台认证保护组件 - 不进行国际化路由重定向
 */
export function AdminAuthGuard({ children, fallback }: AuthGuardProps) {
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
        // 对于管理后台，认证失败时重定向到英文登录页
        router.push("/en/login");
      } finally {
        setIsInitialized(true);
      }
    };

    void initAuth();
  }, [isAuthenticated, getCurrentUser, router]);

  // 显示加载状态
  if (!isInitialized || isLoading) {
    return (
      fallback ?? (
        <div className="min-h-screen flex items-center justify-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      )
    );
  }

  // 未认证时重定向到登录页
  if (!isAuthenticated) {
    router.push("/en/login");
    return null;
  }

  return <>{children}</>;
}
