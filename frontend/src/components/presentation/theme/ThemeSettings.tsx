import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { type Themes, themes } from "@/lib/presentation/themes";
import { cn } from "@/lib/utils";
import { usePresentationState } from "@/states/presentation-state";
import { useTheme } from "next-themes";
import { ImageModelSelector } from "./ImageModelSelector";
import { ThemeModal } from "./ThemeModal";

const PRESENTATION_STYLES = [
  { value: "professional", label: "Professional" },
  { value: "creative", label: "Creative" },
  { value: "minimal", label: "Minimal" },
  { value: "bold", label: "Bold" },
  { value: "elegant", label: "Elegant" },
];

export function ThemeSettings() {
  const { theme: systemTheme } = useTheme();
  const {
    theme,
    setTheme,
    customThemeData,
    isThemeCreatorOpen,
    setIsThemeCreatorOpen,
  } = usePresentationState();

  return (
    <div className="space-y-6">
      <div className="space-y-4">
        <Label className="text-sm font-medium">演示主题</Label>
        <div className="grid grid-cols-2 gap-4">
          {Object.entries(themes).map(([key, themeOption]) => {
            const isSelected = theme === key;
            const mode = systemTheme === "dark" ? "dark" : "light";
            const modeColors = themeOption.colors[mode];

            return (
              <button
                key={key}
                onClick={() => setTheme(key as Themes)}
                className={cn(
                  "relative overflow-hidden rounded-lg border-2 p-4 text-left transition-all hover:shadow-md",
                  isSelected
                    ? "border-primary ring-2 ring-primary/20"
                    : "border-border hover:border-primary/50"
                )}
                style={{
                  backgroundColor: modeColors.background,
                  color: modeColors.text,
                }}
              >
                <div className="mb-3">
                  <h3 className="font-semibold text-sm">{themeOption.name}</h3>
                  <p
                    className="text-xs mt-1"
                    style={{ color: modeColors.muted }}
                  >
                    {themeOption.description}
                  </p>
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
                  <span className="block">Body: {themeOption.fonts.body}</span>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      <div className="space-y-4">
        <ImageModelSelector shouldShowLabel={true} />
      </div>

      <div className="flex justify-center">
        <Button
          variant="outline"
          onClick={() => setIsThemeCreatorOpen(true)}
          className="w-full"
        >
          创建自定义主题
        </Button>
      </div>

      {isThemeCreatorOpen && (
        <ThemeModal>
          <div />
        </ThemeModal>
      )}
    </div>
  );
}
