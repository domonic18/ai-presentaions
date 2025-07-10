"use client";

import { AuthGuard } from "@/components/auth/AuthGuard";
import { PresentationDashboard } from "@/components/presentation/dashboard/PresentationDashboard";
import { useEffect } from "react";

interface PageProps {
  params: {
    locale: string;
  };
}

export default function PresentationPage({ params: { locale } }: PageProps) {
  useEffect(() => {
    // 在客户端设置语言（客户端组件中无法直接调用setRequestLocale）
    // 这里我们通过其他方式确保语言设置正确
  }, [locale]);

  return (
    <AuthGuard>
      <PresentationDashboard />
    </AuthGuard>
  );
}
