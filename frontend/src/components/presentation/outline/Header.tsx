import { useTranslations } from "next-intl";
import { PresentationControls } from "../dashboard/PresentationControls";
import { ModelSelector } from "./ModelSelector";

export function Header() {
  const t = useTranslations("editor.outline");

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <span className="text-sm text-foreground">{t("prompt")}</span>
        <div className="flex items-center gap-4">
          <ModelSelector shouldShowLabel={false} />
          <PresentationControls shouldShowLabel={false} />
        </div>
      </div>
    </div>
  );
}
