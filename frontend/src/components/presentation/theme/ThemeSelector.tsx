"use client";
import {
  getPublicCustomThemes,
  getUserCustomThemes,
  type CustomThemeData,
} from "@/app/_actions/presentation/theme-actions";
import { Button } from "@/components/ui/button";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  themes,
  type ThemeProperties,
  type Themes,
} from "@/lib/presentation/themes";
import { cn } from "@/lib/utils";
import { usePresentationState } from "@/states/presentation-state";
import { useQuery } from "@tanstack/react-query";
import { Palette } from "lucide-react";
import { useTranslations } from "next-intl";
import { useTheme } from "next-themes";
import { useState } from "react";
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
    // 确保theme_data存在且是有效的对象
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

type ThemeId = Themes | `custom-${string}`;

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

// 修改 ThemeSelector 组件，添加国际化支持
// 在组件内部添加 useTranslations 钩子，使用 theme.selector 命名空间
export function ThemeSelector() {
  const { theme: systemTheme } = useTheme();
  const { theme: presentationTheme, setTheme: setPresentationTheme } =
    usePresentationState();
  const [isThemeSheetOpen, setIsThemeSheetOpen] = useState(false);
  const [activeTab, setActiveTab] = useState("my-themes");
  const isDark = systemTheme === "dark";
  // 修改翻译命名空间，使用正确的命名空间
  const t = useTranslations("presentation.buttons");
  const tTheme = useTranslations("theme.selector");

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
    enabled: isThemeSheetOpen,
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
      enabled: isThemeSheetOpen,
      retry: 1,
    });

  // Handle theme selection
  const handleThemeSelect = (
    themeKey: ThemeId,
    customData?: ThemeProperties | null
  ) => {
    setPresentationTheme(themeKey as Themes, customData);
    setIsThemeSheetOpen(false);
  };

  // 渲染自定义主题卡片的函数
  const renderCustomThemeCard = (theme: CustomTheme) => {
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

    // 如果必要的数据不存在，返回一个简化的卡片
    if (!modeColors || !modeShadows) {
      return (
        <button
          key={theme.id}
          onClick={() => handleThemeSelect(theme.id as ThemeId, themeData)}
          className={cn(
            "group relative space-y-2 rounded-lg border p-4 text-left transition-all",
            presentationTheme === theme.id
              ? "border-primary bg-primary/5"
              : "border-muted hover:border-primary/50 hover:bg-muted/50"
          )}
        >
          <div className="font-medium">{theme.name}</div>
          <div className="text-sm text-muted-foreground h-5 truncate">
            {theme.description ?? "Custom theme"}
          </div>
        </button>
      );
    }

    return (
      <button
        key={theme.id}
        onClick={() => handleThemeSelect(theme.id as ThemeId, themeData)}
        className={cn(
          "group relative space-y-2 rounded-lg border p-4 text-left transition-all",
          presentationTheme === theme.id
            ? "border-primary bg-primary/5"
            : "border-muted hover:border-primary/50 hover:bg-muted/50"
        )}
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
    <Sheet open={isThemeSheetOpen} onOpenChange={setIsThemeSheetOpen}>
      <SheetTrigger asChild>
        <Button
          variant="ghost"
          size="sm"
          className="text-muted-foreground hover:text-foreground"
        >
          <Palette className="mr-1 h-4 w-4" />
          {t("theme")}
        </Button>
      </SheetTrigger>
      <SheetContent
        side="right"
        overlay={false}
        className="absolute bottom-0 top-0 w-full max-w-md overflow-y-auto sm:max-w-lg"
        container={
          typeof window === "undefined"
            ? undefined
            : typeof document !== "undefined"
              ? (document.querySelector<HTMLElement>(".sheet-container") ??
                undefined)
              : undefined
        }
      >
        <SheetHeader className="mb-5">
          <SheetTitle>{tTheme("title")}</SheetTitle>
          <SheetDescription>{tTheme("description")}</SheetDescription>
          <div>
            <ThemeCreator>
              <Button>{tTheme("createNew")}</Button>
            </ThemeCreator>
          </div>
        </SheetHeader>

        <Tabs
          defaultValue="my-themes"
          value={activeTab}
          onValueChange={setActiveTab}
        >
          <div className="mb-4">
            <TabsList>
              <TabsTrigger value="my-themes">{tTheme("myThemes")}</TabsTrigger>
              <TabsTrigger value="public-themes">
                {tTheme("publicThemes")}
              </TabsTrigger>
            </TabsList>
          </div>

          <TabsContent value="my-themes">
            {isLoadingUserThemes ? (
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                {[1, 2, 3, 4].map((i) => (
                  <ThemeCardSkeleton key={i} />
                ))}
              </div>
            ) : userThemes.length > 0 ? (
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                {userThemes.map((theme) => renderCustomThemeCard(theme))}
              </div>
            ) : (
              <div className="flex h-64 flex-col items-center justify-center">
                <p className="mb-4 text-muted-foreground">
                  {tTheme("noThemes")}
                </p>
                <ThemeCreator>
                  <Button>{tTheme("createFirst")}</Button>
                </ThemeCreator>
              </div>
            )}
          </TabsContent>

          <TabsContent value="public-themes">
            {isLoadingPublicThemes ? (
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                {[1, 2, 3, 4].map((i) => (
                  <ThemeCardSkeleton key={i} />
                ))}
              </div>
            ) : publicThemes.length > 0 ? (
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                {publicThemes.map((theme) => {
                  const cardElement = renderCustomThemeCard(theme);
                  if (!cardElement) return null;

                  // 处理用户名称显示
                  const displayName = theme.userName ?? "Unknown";
                  const truncatedName =
                    displayName.length > 10
                      ? `${displayName.substring(0, 10)}...`
                      : displayName;

                  // 为公开主题添加作者信息，修改为卡片内部底部显示
                  return (
                    <div key={theme.id} className="relative">
                      <button
                        className="group relative space-y-2 rounded-lg border p-4 pb-8 text-left transition-all border-primary bg-primary/5 w-full"
                        onClick={() =>
                          handleThemeSelect(
                            `custom-${theme.id}`,
                            theme.themeData
                          )
                        }
                        style={{
                          borderRadius: theme.themeData.borderRadius,
                          boxShadow: isDark
                            ? theme.themeData.shadows?.dark?.card
                            : theme.themeData.shadows?.light?.card,
                          transition: theme.themeData.transitions?.default,
                          backgroundColor: isDark
                            ? "rgba(0,0,0,0.3)"
                            : "rgba(255,255,255,0.9)",
                        }}
                      >
                        <div
                          className="font-medium"
                          style={{
                            color: isDark
                              ? theme.themeData.colors?.dark?.heading
                              : theme.themeData.colors?.light?.heading,
                            fontFamily: theme.themeData.fonts?.heading,
                          }}
                        >
                          {theme.name}
                        </div>
                        <div
                          className="text-sm h-5 truncate"
                          style={{
                            color: isDark
                              ? theme.themeData.colors?.dark?.text
                              : theme.themeData.colors?.light?.text,
                            fontFamily: theme.themeData.fonts?.body,
                          }}
                        >
                          {theme.description ?? "Custom theme"}
                        </div>
                        <div className="flex gap-2">
                          {[
                            isDark
                              ? theme.themeData.colors?.dark?.primary
                              : theme.themeData.colors?.light?.primary,
                            isDark
                              ? theme.themeData.colors?.dark?.secondary
                              : theme.themeData.colors?.light?.secondary,
                            isDark
                              ? theme.themeData.colors?.dark?.accent
                              : theme.themeData.colors?.light?.accent,
                          ].map((color, i) => (
                            <div
                              key={i}
                              className="h-4 w-4 rounded-full ring-1 ring-inset ring-white/10"
                              style={{ backgroundColor: color }}
                            />
                          ))}
                        </div>
                        <div
                          className="absolute bottom-2 left-2 text-xs bg-background/80 px-1.5 py-0.5 rounded"
                          style={{
                            color: isDark
                              ? theme.themeData.colors?.dark?.muted
                              : theme.themeData.colors?.light?.muted,
                          }}
                        >
                          By {truncatedName}
                        </div>
                      </button>
                    </div>
                  );
                })}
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

        <div className="mt-8">
          <h3 className="mb-4 text-lg font-semibold">
            {tTheme("builtInThemes")}
          </h3>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {Object.entries(themes).map(([key, themeOption]) => {
              const modeColors = isDark
                ? themeOption.colors.dark
                : themeOption.colors.light;
              const modeShadows = isDark
                ? themeOption.shadows.dark
                : themeOption.shadows.light;

              return (
                <button
                  key={key}
                  onClick={() => handleThemeSelect(key as ThemeId)}
                  className={cn(
                    "group relative space-y-2 rounded-lg border p-4 text-left transition-all",
                    presentationTheme === key
                      ? "border-primary bg-primary/5"
                      : "border-muted hover:border-primary/50 hover:bg-muted/50"
                  )}
                  style={{
                    borderRadius: themeOption.borderRadius,
                    boxShadow: modeShadows.card,
                    transition: themeOption.transitions.default,
                    backgroundColor:
                      presentationTheme === key
                        ? `${modeColors.primary}${isDark ? "15" : "08"}`
                        : isDark
                          ? "rgba(0,0,0,0.3)"
                          : "rgba(255,255,255,0.9)",
                  }}
                >
                  <div
                    className="font-medium"
                    style={{
                      color: modeColors.heading,
                      fontFamily: themeOption.fonts.heading,
                    }}
                  >
                    {themeOption.name}
                  </div>
                  <div
                    className="text-sm"
                    style={{
                      color: modeColors.text,
                      fontFamily: themeOption.fonts.body,
                    }}
                  >
                    {themeOption.description}
                  </div>
                  <div className="flex gap-2">
                    {[
                      modeColors.primary,
                      modeColors.secondary,
                      modeColors.accent,
                    ].map((color, i) => (
                      <div
                        key={i}
                        className="h-4 w-4 rounded-full ring-1 ring-inset ring-white/10"
                        style={{ backgroundColor: color }}
                      />
                    ))}
                  </div>
                  <div
                    className="mt-2 text-xs"
                    style={{ color: modeColors.muted }}
                  >
                    <span className="block">
                      Heading: {themeOption.fonts.heading}
                    </span>
                    <span className="block">
                      Body: {themeOption.fonts.body}
                    </span>
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </SheetContent>
    </Sheet>
  );
}
