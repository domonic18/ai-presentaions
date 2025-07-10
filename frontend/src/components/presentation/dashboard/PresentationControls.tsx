import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { usePresentationState } from "@/states/presentation-state";
import { Layout } from "lucide-react";
import { useTranslations } from "next-intl";

export function PresentationControls({
  shouldShowLabel = true,
}: {
  shouldShowLabel?: boolean;
}) {
  const t = useTranslations("dashboard.controls");
  const tLanguages = useTranslations("dashboard.languages");
  const tPageStyles = useTranslations("dashboard.pageStyles");

  const {
    numSlides,
    setNumSlides,
    language,
    setLanguage,
    pageStyle,
    setPageStyle,
  } = usePresentationState();

  return (
    <div className="flex items-center gap-4">
      {/* Number of Slides */}
      <div>
        {shouldShowLabel && (
          <label className="mb-2 block text-sm font-medium text-gray-700 dark:text-gray-300">
            {t("numSlides")}
          </label>
        )}
        <Select
          value={String(numSlides)}
          onValueChange={(v) => setNumSlides(Number(v))}
        >
          <SelectTrigger>
            <SelectValue placeholder={t("numSlidesPlaceholder")} />
          </SelectTrigger>
          <SelectContent>
            {[1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30].map((num) => (
              <SelectItem key={num} value={String(num)}>
                {t("slidesCount", { count: num })}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {/* Language */}
      <div>
        {shouldShowLabel && (
          <label className="mb-2 block text-sm font-medium text-gray-700 dark:text-gray-300">
            {t("language")}
          </label>
        )}
        <Select value={language} onValueChange={setLanguage}>
          <SelectTrigger>
            <SelectValue placeholder={t("languagePlaceholder")} />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="en-US">{tLanguages("en-US")}</SelectItem>
            <SelectItem value="pt">{tLanguages("pt")}</SelectItem>
            <SelectItem value="es">{tLanguages("es")}</SelectItem>
            <SelectItem value="fr">{tLanguages("fr")}</SelectItem>
            <SelectItem value="de">{tLanguages("de")}</SelectItem>
            <SelectItem value="it">{tLanguages("it")}</SelectItem>
            <SelectItem value="ja">{tLanguages("ja")}</SelectItem>
            <SelectItem value="ko">{tLanguages("ko")}</SelectItem>
            <SelectItem value="zh">{tLanguages("zh")}</SelectItem>
            <SelectItem value="ru">{tLanguages("ru")}</SelectItem>
            <SelectItem value="hi">{tLanguages("hi")}</SelectItem>
            <SelectItem value="ar">{tLanguages("ar")}</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Page Style */}
      <div>
        {shouldShowLabel && (
          <label className="mb-2 block text-sm font-medium text-gray-700 dark:text-gray-300">
            {t("pageStyle")}
          </label>
        )}
        <Select value={pageStyle} onValueChange={setPageStyle}>
          <SelectTrigger>
            <SelectValue placeholder={t("pageStylePlaceholder")} />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="default">
              <div className="flex items-center gap-2">
                <Layout className="h-4 w-4" />
                {tPageStyles("default")}
              </div>
            </SelectItem>
            <SelectItem value="minimal">
              <div className="flex items-center gap-2">
                <Layout className="h-4 w-4" />
                {tPageStyles("minimal")}
              </div>
            </SelectItem>
            <SelectItem value="professional">
              <div className="flex items-center gap-2">
                <Layout className="h-4 w-4" />
                {tPageStyles("professional")}
              </div>
            </SelectItem>
            <SelectItem value="creative">
              <div className="flex items-center gap-2">
                <Layout className="h-4 w-4" />
                {tPageStyles("creative")}
              </div>
            </SelectItem>
            <SelectItem value="modern">
              <div className="flex items-center gap-2">
                <Layout className="h-4 w-4" />
                {tPageStyles("modern")}
              </div>
            </SelectItem>
            <SelectItem value="classic">
              <div className="flex items-center gap-2">
                <Layout className="h-4 w-4" />
                {tPageStyles("classic")}
              </div>
            </SelectItem>
          </SelectContent>
        </Select>
      </div>
    </div>
  );
}
