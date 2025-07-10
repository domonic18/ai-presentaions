"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useAuthStore } from "@/lib/auth/auth-store";
import { zodResolver } from "@hookform/resolvers/zod";
import { Eye, EyeOff, Lock, Mail, User } from "lucide-react";
import { useRouter } from "next/navigation";
import React, { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

// 表单验证架构
const registerSchema = z
  .object({
    name: z.string().min(2, "姓名至少需要2个字符"),
    email: z.string().email("请输入有效的邮箱地址"),
    password: z.string().min(8, "密码至少需要8个字符"),
    confirmPassword: z.string(),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: "密码确认不匹配",
    path: ["confirmPassword"],
  });

type RegisterFormData = z.infer<typeof registerSchema>;

const RegisterPage: React.FC = () => {
  const router = useRouter();
  const {
    register: registerUser,
    isLoading,
    error,
    clearError,
    isAuthenticated,
  } = useAuthStore();
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [registrationSuccess, setRegistrationSuccess] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterFormData>({
    resolver: zodResolver(registerSchema),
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

  const onSubmit = async (data: RegisterFormData) => {
    try {
      const { confirmPassword, ...registerData } = data;

      await registerUser(registerData);
      setRegistrationSuccess(true);
      // 注册成功，显示成功消息，引导用户登录
      setTimeout(() => {
        router.push("/login");
      }, 3000);
    } catch (err) {
      console.error("注册失败:", err);
    }
  };

  if (registrationSuccess) {
    return (
      <div className="text-center space-y-8">
        <div>
          <h2 className="text-center text-2xl font-bold">注册成功！</h2>
          <p className="mt-2 text-center text-sm text-muted-foreground">
            您的账户已创建成功。正在跳转到登录页面...
          </p>
        </div>
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto"></div>
      </div>
    );
  }

  return (
    <div>
      <div>
        <h2 className="text-center text-2xl font-bold">创建您的账户</h2>
        <p className="mt-2 text-center text-sm text-muted-foreground">
          已有账户？{" "}
          <a
            href="/login"
            className="font-medium text-blue-500 hover:text-blue-400"
          >
            立即登录
          </a>
        </p>
      </div>

      <form className="mt-8 space-y-6" onSubmit={handleSubmit(onSubmit)}>
        <div className="space-y-4">
          <div>
            <label htmlFor="name" className="block text-sm font-medium">
              姓名
            </label>
            <div className="mt-1 relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <User className="h-5 w-5 text-muted-foreground" />
              </div>
              <Input
                id="name"
                type="text"
                className="pl-10 block w-full bg-background text-foreground border-input"
                placeholder="输入您的姓名"
                {...register("name")}
              />
              {errors.name && (
                <p className="mt-1 text-sm text-red-500">
                  {errors.name.message}
                </p>
              )}
            </div>
          </div>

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

          <div>
            <label
              htmlFor="confirmPassword"
              className="block text-sm font-medium"
            >
              确认密码
            </label>
            <div className="mt-1 relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <Lock className="h-5 w-5 text-muted-foreground" />
              </div>
              <Input
                id="confirmPassword"
                type={showConfirmPassword ? "text" : "password"}
                className="pl-10 pr-10 block w-full bg-background text-foreground border-input"
                placeholder="再次输入您的密码"
                {...register("confirmPassword")}
              />
              <button
                type="button"
                className="absolute inset-y-0 right-0 pr-3 flex items-center"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
              >
                {showConfirmPassword ? (
                  <EyeOff className="h-5 w-5 text-muted-foreground hover:text-foreground" />
                ) : (
                  <Eye className="h-5 w-5 text-muted-foreground hover:text-foreground" />
                )}
              </button>
              {errors.confirmPassword && (
                <p className="mt-1 text-sm text-red-500">
                  {errors.confirmPassword.message}
                </p>
              )}
            </div>
          </div>
        </div>

        <div className="flex items-center">
          <input
            id="terms"
            name="terms"
            type="checkbox"
            required
            className="h-4 w-4 rounded border-accent text-primary focus:ring-primary"
          />
          <label htmlFor="terms" className="ml-2 block text-sm">
            我同意
            <a href="#" className="text-blue-500 hover:text-blue-400 mx-1">
              服务条款
            </a>
            和
            <a href="#" className="text-blue-500 hover:text-blue-400 mx-1">
              隐私政策
            </a>
          </label>
        </div>

        {error && (
          <div className="text-red-500 text-sm text-center bg-red-900/20 border border-red-800 rounded-md p-3">
            {error}
          </div>
        )}

        <Button type="submit" disabled={isLoading} className="w-full">
          {isLoading ? "注册中..." : "创建账户"}
        </Button>
      </form>
    </div>
  );
};

export default RegisterPage;
