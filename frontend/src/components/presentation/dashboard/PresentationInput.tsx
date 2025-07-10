import { Button } from "@/components/ui/button";
import { usePresentationState } from "@/states/presentation-state";
import { Zap } from "lucide-react";
import { useTranslations } from "next-intl";

export function PresentationInput() {
  const t = useTranslations("dashboard.input");
  const { presentationInput, setPresentationInput, setShowTemplates } =
    usePresentationState();

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300">
          {t("label")}
        </label>
        <Button
          variant="outline"
          onClick={() => setShowTemplates(true)}
          className="gap-2"
        >
          <Zap className="h-4 w-4" />
          {t("templatesButton")}
        </Button>
      </div>
      <div className="relative">
        <textarea
          value={presentationInput}
          onChange={(e) => setPresentationInput(e.target.value)}
          placeholder={t("placeholder")}
          className="h-32 w-full rounded-xl border border-gray-200 bg-white p-4 text-lg text-gray-900 placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-primary dark:border-gray-700 dark:bg-black dark:text-white"
        />
      </div>
    </div>
  );
}
