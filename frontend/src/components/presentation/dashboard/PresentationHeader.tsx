import { useTranslations } from "next-intl";

export function PresentationHeader() {
  const t = useTranslations("dashboard.header");

  return (
    <div className="space-y-6 text-center">
      <h1 className="text-5xl font-bold text-gray-900 dark:text-white">
        {t("title")}
        <br />
        {t("subtitle")}
      </h1>
    </div>
  );
}
