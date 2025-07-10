"use client";

import { useTranslations } from "next-intl";

export default function TestPage() {
  const t = useTranslations("common");

  return (
    <div className="min-h-screen bg-white text-black p-8">
      <h1 className="text-4xl font-bold mb-4">Test Page</h1>
      <p className="text-xl mb-4">
        This is a simple test page to verify routing works.
      </p>
      <p className="text-lg mb-4">Translation test: {t("loading")}</p>
      <p className="text-base">
        If you can see the translation above, internationalization is working!
      </p>
    </div>
  );
}
