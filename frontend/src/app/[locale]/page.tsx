"use client";

import { useAuthStore } from "@/lib/auth/auth-store";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

interface PageProps {
  params: {
    locale: string;
  };
}

export default function HomePage({ params: { locale } }: PageProps) {
  const router = useRouter();
  const { isAuthenticated, getCurrentUser } = useAuthStore();
  const [hasRedirected, setHasRedirected] = useState(false);

  useEffect(() => {
    // 防止重复重定向
    if (hasRedirected) return;

    const handleRedirect = async () => {
      try {
        // 如果已经认证，直接跳转到 presentation 页面
        if (isAuthenticated) {
          setHasRedirected(true);
          router.replace(`/${locale}/presentation`);
          return;
        }

        // 尝试获取当前用户信息
        try {
          await getCurrentUser();
          // 如果成功获取到用户信息，说明有有效的 token
          setHasRedirected(true);
          router.replace(`/${locale}/presentation`);
        } catch (error) {
          // 获取用户信息失败，说明未登录，跳转到登录页面
          setHasRedirected(true);
          router.replace(`/${locale}/login`);
        }
      } catch (error) {
        // 出现错误，跳转到登录页面
        setHasRedirected(true);
        router.replace(`/${locale}/login`);
      }
    };

    handleRedirect();
  }, [isAuthenticated, hasRedirected, locale, router]);

  // 显示加载状态
  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
    </div>
  );
}
