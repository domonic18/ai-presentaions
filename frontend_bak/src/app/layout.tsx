import type { Metadata } from "next";
// import { Geist, Geist_Mono } from "next/font/google";
import ReduxProvider from "../components/providers/ReduxProvider";
import "./globals.css";

// 暂时使用系统字体避免Google Fonts连接问题
// const geistSans = Geist({
//   variable: "--font-geist-sans",
//   subsets: ["latin"],
// });

// const geistMono = Geist_Mono({
//   variable: "--font-geist-mono",
//   subsets: ["latin"],
// });

export const metadata: Metadata = {
  title: "AI幻灯片助手",
  description: "基于AI的智能幻灯片制作工具",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN" suppressHydrationWarning>
      <body className="antialiased font-sans" suppressHydrationWarning>
        <ReduxProvider>{children}</ReduxProvider>
      </body>
    </html>
  );
}
