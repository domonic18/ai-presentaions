"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useAuthStore } from "@/lib/auth/auth-store";
import { zodResolver } from "@hookform/resolvers/zod";
import { Eye, EyeOff, Lock, Mail } from "lucide-react";
import { useRouter } from "next/navigation";
import React, { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

// 表单验证架构
const loginSchema = z.object({
  email: z.string().email("请输入有效的邮箱地址"),
  password: z.string().min(8, "密码至少需要8个字符"),
});

type LoginFormData = z.infer<typeof loginSchema>;

const LoginPage: React.FC = () => {
  const router = useRouter();
  const { login, isLoading, error, clearError, isAuthenticated } =
    useAuthStore();
  const [showPassword, setShowPassword] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
  });

  // 清除错误信息
  useEffect(() => {
    clearError();
  }, [clearError]);

  // 如果已登录，重定向到dashboard
  useEffect(() => {
    // 只有当用户明确已认证时才重定向
    // 避免在初始化状态下尝试重定向
    if (isAuthenticated && !isLoading) {
      router.push("/presentation");
    }
  }, [isAuthenticated, router, isLoading]);

  const onSubmit = async (data: LoginFormData) => {
    try {
      await login(data);
      // 登录成功后会自动重定向
    } catch (err) {
      // 错误已经在store中处理
      console.error("登录失败:", err);
    }
  };

  return (
    <div>
      <div>
        <h2 className="text-center text-2xl font-bold">登录您的账户</h2>
        <p className="mt-2 text-center text-sm text-muted-foreground">
          还没有账户？{" "}
          <a
            href="/register"
            className="font-medium text-blue-500 hover:text-blue-400"
          >
            立即注册
          </a>
        </p>
      </div>

      <form className="mt-8 space-y-6" onSubmit={handleSubmit(onSubmit)}>
        <div className="space-y-4">
          <div>
            <label htmlFor="email" className="block text-sm font-medium">
              邮箱地址
            </label>
            <div className="mt-1 relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <Mail className="h-5 w-5 text-muted-foreground" />
              </div>
              <Input
                id="email"
                type="email"
                className="pl-10 block w-full bg-background text-foreground border-input"
                placeholder="输入您的邮箱地址"
                {...register("email")}
              />
              {errors.email && (
                <p className="mt-1 text-sm text-red-500">
                  {errors.email.message}
                </p>
              )}
            </div>
          </div>

          <div>
            <label htmlFor="password" className="block text-sm font-medium">
              密码
            </label>
            <div className="mt-1 relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <Lock className="h-5 w-5 text-muted-foreground" />
              </div>
              <Input
                id="password"
                type={showPassword ? "text" : "password"}
                className="pl-10 pr-10 block w-full bg-background text-foreground border-input"
                placeholder="输入您的密码"
                {...register("password")}
              />
              <button
                type="button"
                className="absolute inset-y-0 right-0 pr-3 flex items-center"
                onClick={() => setShowPassword(!showPassword)}
              >
                {showPassword ? (
                  <EyeOff className="h-5 w-5 text-muted-foreground hover:text-foreground" />
                ) : (
                  <Eye className="h-5 w-5 text-muted-foreground hover:text-foreground" />
                )}
              </button>
              {errors.password && (
                <p className="mt-1 text-sm text-red-500">
                  {errors.password.message}
                </p>
              )}
            </div>
          </div>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <input
              id="remember-me"
              name="remember-me"
              type="checkbox"
              className="h-4 w-4 rounded border-accent text-primary focus:ring-primary"
            />
            <label htmlFor="remember-me" className="ml-2 block text-sm">
              记住我
            </label>
          </div>

          <div className="text-sm">
            <a
              href="#"
              className="font-medium text-blue-500 hover:text-blue-400"
            >
              忘记密码？
            </a>
          </div>
        </div>

        {error && (
          <div className="text-red-500 text-sm text-center bg-red-900/20 border border-red-800 rounded-md p-3">
            {error}
          </div>
        )}

        <Button type="submit" disabled={isLoading} className="w-full">
          {isLoading ? "登录中..." : "登录"}
        </Button>
      </form>
    </div>
  );
};

export default LoginPage;
