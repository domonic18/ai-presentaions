"use client";

import {
  getPublicCustomThemes,
  getUserCustomThemes,
  type CustomThemeData,
} from "@/app/_actions/presentation/theme-actions";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { type ThemeProperties } from "@/lib/presentation/themes";
import { usePresentationState } from "@/states/presentation-state";
import { useQuery } from "@tanstack/react-query";
import { Plus, X } from "lucide-react";
import { useTheme } from "next-themes";
import { useState, type ReactNode } from "react";
import { ThemeCreator } from "./ThemeCreator";

// 转换后端数据格式为前端期望的格式
interface CustomTheme {
  id: string;
  name: string;
  description?: string;
  themeData: ThemeProperties;
  isPublic: boolean;
  logoUrl?: string;
  userId: string;
  userName?: string;
}

// 数据转换函数
function convertToCustomTheme(
  backendData: CustomThemeData
): CustomTheme | null {
  try {
    // 确保theme_data存在且是有效的ThemeProperties
    if (!backendData.theme_data || typeof backendData.theme_data !== "object") {
      console.warn("Invalid theme_data for theme:", backendData.id);
      return null;
    }

    // 从后端数据构建完整的ThemeProperties对象
    const rawThemeData = backendData.theme_data;

    // 验证必要的属性是否存在
    if (!rawThemeData.colors || !rawThemeData.fonts || !rawThemeData.shadows) {
      console.warn(
        "Missing required theme properties for theme:",
        backendData.id
      );
      return null;
    }

    // 构建完整的ThemeProperties对象
    const themeData: ThemeProperties = {
      name: backendData.name,
      description: backendData.description ?? "",
      colors: rawThemeData.colors as ThemeProperties["colors"],
      fonts: rawThemeData.fonts as ThemeProperties["fonts"],
      borderRadius: rawThemeData.borderRadius as string,
      transitions: rawThemeData.transitions as ThemeProperties["transitions"],
      shadows: rawThemeData.shadows as ThemeProperties["shadows"],
    };

    return {
      id: backendData.id,
      name: backendData.name,
      description: backendData.description,
      themeData,
      isPublic: backendData.is_public,
      logoUrl: backendData.logo_url,
      userId: backendData.user_id,
      userName: backendData.user_name,
    };
  } catch (error) {
    console.error("Error converting theme data:", error);
    return null;
  }
}

function ThemeCardSkeleton() {
  return (
    <div className="space-y-2 rounded-lg border p-4">
      <Skeleton className="h-6 w-32" />
      <Skeleton className="h-4 w-48" />
      <div className="flex gap-2">
        <Skeleton className="h-4 w-4 rounded-full" />
        <Skeleton className="h-4 w-4 rounded-full" />
        <Skeleton className="h-4 w-4 rounded-full" />
      </div>
    </div>
  );
}

export function ThemeModal({ children }: { children?: ReactNode }) {
  const [isOpen, setIsOpen] = useState(false);
  const [activeTab, setActiveTab] = useState("my-themes");
  const { setTheme } = usePresentationState();
  const { resolvedTheme } = useTheme();
  const isDark = resolvedTheme === "dark";

  // Fetch user themes with React Query
  const { data: userThemes = [], isLoading: isLoadingUserThemes } = useQuery({
    queryKey: ["userThemes"],
    queryFn: async () => {
      const result = await getUserCustomThemes();
      if (result.success && result.data) {
        // 转换数据格式并过滤掉无效的主题
        return result.data
          .map(convertToCustomTheme)
          .filter((theme): theme is CustomTheme => theme !== null);
      }
      return [];
    },
    enabled: isOpen,
  });

  // Fetch public themes with React Query
  const { data: publicThemes = [], isLoading: isLoadingPublicThemes } =
    useQuery({
      queryKey: ["publicThemes"],
      queryFn: async () => {
        const result = await getPublicCustomThemes();
        if (result.success && result.data) {
          // 转换数据格式并过滤掉无效的主题
          return result.data
            .map(convertToCustomTheme)
            .filter((theme): theme is CustomTheme => theme !== null);
        }
        return [];
      },
      enabled: isOpen,
    });

  const handleSelectTheme = (theme: CustomTheme) => {
    // Instead of just passing the ID, pass the full theme data
    setTheme(theme.id, theme.themeData);
    setIsOpen(false);
  };

  // 渲染主题卡片的函数
  const renderThemeCard = (theme: CustomTheme, showAuthor = false) => {
    // 确保theme和themeData存在
    if (!theme?.themeData) {
      return null;
    }

    const themeData = theme.themeData;

    // 安全地访问颜色和阴影数据
    const modeColors = isDark
      ? themeData.colors?.dark
      : themeData.colors?.light;
    const modeShadows = isDark
      ? themeData.shadows?.dark
      : themeData.shadows?.light;

    // 处理用户名称显示
    let authorElement: React.ReactNode = null;
    if (showAuthor) {
      const displayName = theme.userName ?? "Unknown";
      const truncatedName =
        displayName.length > 7
          ? `${displayName.substring(0, 7)}...`
          : displayName;
      authorElement = (
        <div
          className="absolute bottom-2 left-2 text-xs bg-background/80 px-1.5 py-0.5 rounded"
          style={{
            color: modeColors?.muted,
          }}
        >
          By {truncatedName}
        </div>
      );
    }

    // 如果必要的数据不存在，返回一个简化的卡片
    if (!modeColors || !modeShadows) {
      return (
        <button
          key={theme.id}
          onClick={() => handleSelectTheme(theme)}
          className="group relative space-y-2 rounded-lg border p-4 pb-8 text-left transition-all hover:border-primary/50 hover:bg-muted/50 w-full"
        >
          <div className="font-medium">{theme.name}</div>
          <div className="text-sm text-muted-foreground h-5 truncate">
            {theme.description ?? "Custom theme"}
          </div>
          {authorElement}
        </button>
      );
    }

    return (
      <button
        key={theme.id}
        onClick={() => handleSelectTheme(theme)}
        className="group relative space-y-2 rounded-lg border p-4 pb-8 text-left transition-all hover:border-primary/50 hover:bg-muted/50 w-full"
        style={{
          borderRadius: themeData.borderRadius,
          boxShadow: modeShadows.card,
          transition: themeData.transitions?.default,
          backgroundColor: isDark ? "rgba(0,0,0,0.3)" : "rgba(255,255,255,0.9)",
        }}
      >
        <div
          className="font-medium"
          style={{
            color: modeColors.heading,
            fontFamily: themeData.fonts?.heading,
          }}
        >
          {theme.name}
        </div>
        <div
          className="text-sm h-5 truncate"
          style={{
            color: modeColors.text,
            fontFamily: themeData.fonts?.body,
          }}
        >
          {theme.description ?? "Custom theme"}
        </div>
        {authorElement}
        <div className="flex gap-2">
          {[modeColors.primary, modeColors.secondary, modeColors.accent].map(
            (color, i) => (
              <div
                key={i}
                className="h-4 w-4 rounded-full ring-1 ring-inset ring-white/10"
                style={{ backgroundColor: color }}
              />
            )
          )}
        </div>
      </button>
    );
  };

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger asChild>
        {children ? children : <Button variant="link">More Themes</Button>}
      </DialogTrigger>
      <DialogContent
        shouldHaveClose={false}
        className="h-[60vh] max-w-5xl overflow-auto"
      >
        <div className="flex h-full flex-col ">
          <Tabs
            defaultValue="my-themes"
            value={activeTab}
            onValueChange={setActiveTab}
          >
            <div className="mb-4 flex items-center justify-between">
              <TabsList>
                <TabsTrigger value="my-themes">My Themes</TabsTrigger>
                <TabsTrigger value="public-themes">Public Themes</TabsTrigger>
              </TabsList>

              <div className="flex gap-2">
                <ThemeCreator>
                  <Button>
                    <Plus className="mr-1 size-4"></Plus>
                    Create New Theme
                  </Button>
                </ThemeCreator>

                <DialogClose asChild>
                  <Button size={"icon"} variant={"ghost"}>
                    <X className="size-4"> </X>
                  </Button>
                </DialogClose>
              </div>
            </div>

            <TabsContent value="my-themes">
              {isLoadingUserThemes ? (
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {[1, 2, 3, 4, 5, 6].map((i) => (
                    <ThemeCardSkeleton key={i} />
                  ))}
                </div>
              ) : userThemes.length > 0 ? (
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {userThemes.map((theme) => renderThemeCard(theme))}
                </div>
              ) : (
                <div className="flex h-64 flex-col items-center justify-center">
                  <p className="mb-4 text-muted-foreground">
                    You haven&apos;t created any themes yet
                  </p>
                  <ThemeCreator>
                    <Button>Create Your First Theme</Button>
                  </ThemeCreator>
                </div>
              )}
            </TabsContent>

            <TabsContent value="public-themes">
              {isLoadingPublicThemes ? (
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {[1, 2, 3, 4, 5, 6].map((i) => (
                    <ThemeCardSkeleton key={i} />
                  ))}
                </div>
              ) : publicThemes.length > 0 ? (
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {publicThemes.map((theme) => renderThemeCard(theme, true))}
                </div>
              ) : (
                <div className="flex h-64 items-center justify-center">
                  <p className="text-muted-foreground">
                    No public themes available
                  </p>
                </div>
              )}
            </TabsContent>
          </Tabs>
        </div>
      </DialogContent>
    </Dialog>
  );
}
