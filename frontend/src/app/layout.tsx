import { ClientAuthInitializer } from "@/components/auth/ClientAuthInitializer";
import TanStackQueryProvider from "@/provider/TanstackProvider";
import { ThemeProvider } from "@/provider/theme-provider";
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI幻灯片助手",
  description: "基于AI的幻灯片生成和编辑平台",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <TanStackQueryProvider>
      <html lang="zh-CN" suppressHydrationWarning>
        <head />
        <body className="font-sans antialiased bg-background text-foreground">
          <ThemeProvider
            attribute="class"
            defaultTheme="dark"
            enableSystem={false}
          >
            <ClientAuthInitializer>{children}</ClientAuthInitializer>
          </ThemeProvider>
        </body>
      </html>
    </TanStackQueryProvider>
  );
}
