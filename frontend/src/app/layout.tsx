import { ClientAuthInitializer } from "@/components/auth/ClientAuthInitializer";
import { Toaster } from "@/components/ui/sonner";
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
    <html suppressHydrationWarning>
      <head />
      <body className="font-sans antialiased bg-background text-foreground">
        <TanStackQueryProvider>
          <ThemeProvider
            attribute="class"
            defaultTheme="dark"
            enableSystem={false}
            disableTransitionOnChange
          >
            <ClientAuthInitializer>{children}</ClientAuthInitializer>
            <Toaster />
          </ThemeProvider>
        </TanStackQueryProvider>
      </body>
    </html>
  );
}
