"use client";

import { useRouter } from "next/navigation";
import React, { useEffect } from "react";
import { useAppDispatch, useAppSelector } from "../../hooks/redux";
import { loadTokensFromStorage } from "../../store/slices/authSlice";

interface AuthProviderProps {
  children: React.ReactNode;
}

// 需要认证的路由列表
const PROTECTED_ROUTES = ["/dashboard", "/create", "/editor", "/play"];

// 已认证用户不应访问的路由
const AUTH_ROUTES = ["/login", "/register"];

const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const dispatch = useAppDispatch();
  const router = useRouter();
  const { isAuthenticated, isInitialized } = useAppSelector(
    (state) => state.auth
  );

  // 应用启动时初始化认证状态
  useEffect(() => {
    dispatch(loadTokensFromStorage());
  }, [dispatch]);

  // 路由保护逻辑
  useEffect(() => {
    if (!isInitialized) {
      // 认证状态未初始化，等待
      return;
    }

    const currentPath = window.location.pathname;

    // 检查是否是受保护的路由
    const isProtectedRoute = PROTECTED_ROUTES.some((route) =>
      currentPath.startsWith(route)
    );

    // 检查是否是认证相关路由
    const isAuthRoute = AUTH_ROUTES.some((route) =>
      currentPath.startsWith(route)
    );

    if (isProtectedRoute && !isAuthenticated) {
      // 访问受保护路由但未认证，重定向到登录页
      router.push("/login");
    } else if (isAuthRoute && isAuthenticated) {
      // 已认证用户访问登录/注册页，重定向到dashboard
      router.push("/dashboard");
    }
  }, [isAuthenticated, isInitialized, router]);

  // 如果认证状态未初始化，显示加载状态
  if (!isInitialized) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">正在加载...</p>
        </div>
      </div>
    );
  }

  return <>{children}</>;
};

export default AuthProvider;
