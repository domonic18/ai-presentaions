import { setRequestLocale } from "next-intl/server";
import React from "react";

interface PresentationLayoutProps {
  children: React.ReactNode;
  params: {
    locale: string;
  };
}

export default function PresentationLayout({
  children,
  params: { locale },
}: PresentationLayoutProps) {
  // 启用静态渲染
  setRequestLocale(locale);

  return <div className="min-h-screen">{children}</div>;
}
