"use client";

import { SharedLayout } from "@/components/ui/shared-layout";

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <SharedLayout showHeader={true} title="AI幻灯片助手 - 用户认证">
      <div className="flex items-center justify-center min-h-[calc(100vh-3rem)]">
        <div className="w-full max-w-md p-6 space-y-6 bg-card rounded-lg shadow-lg border border-accent">
          {children}
        </div>
      </div>
    </SharedLayout>
  );
}
