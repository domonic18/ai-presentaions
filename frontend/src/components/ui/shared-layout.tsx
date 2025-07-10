"use client";

import SideBarDropdown from "@/components/auth/Dropdown";
import { Brain } from "@/components/ui/icons";
import { useTheme } from "next-themes";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect } from "react";

interface SharedLayoutProps {
  children: React.ReactNode;
  title?: string;
  showHeader?: boolean;
  showFooter?: boolean;
}

export function SharedLayout({
  children,
  title = "AI幻灯片助手",
  showHeader = true,
  showFooter = false,
}: SharedLayoutProps) {
  const { setTheme } = useTheme();
  const pathname = usePathname();

  // 获取当前语言
  const getLocale = () => {
    const segments = pathname.split("/");
    return segments[1] && ["en", "zh"].includes(segments[1])
      ? segments[1]
      : "en";
  };

  // 强制使用暗色主题
  useEffect(() => {
    setTheme("dark");
  }, [setTheme]);

  return (
    <div className="min-h-screen flex flex-col bg-background text-foreground">
      {showHeader && (
        <header className="flex h-12 w-full items-center justify-between border-b border-accent bg-background px-4">
          <div className="flex items-center gap-2">
            <Link
              href={`/${getLocale()}`}
              className="text-muted-foreground hover:text-foreground"
            >
              <Brain className="h-5 w-5"></Brain>
            </Link>
            <span className="font-medium">{title}</span>
          </div>

          {/* Right section with user dropdown */}
          <div className="flex items-center gap-2">
            <SideBarDropdown />
          </div>
        </header>
      )}

      <main className="flex-1">{children}</main>

      {showFooter && (
        <footer className="border-t border-accent py-4 px-6 text-center text-sm text-muted-foreground">
          <p>© {new Date().getFullYear()} AI幻灯片助手. 保留所有权利.</p>
        </footer>
      )}
    </div>
  );
}
