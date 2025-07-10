import { type fetchPresentations } from "@/app/_actions/presentation/fetchPresentations";
import { Button } from "@/components/ui/button";
import examplePrompts, { type ExamplePrompt } from "@/config/example-prompts";
import { usePresentationState } from "@/states/presentation-state";
import { type InfiniteData, useQuery } from "@tanstack/react-query";
import { Shuffle } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";

type Presentation = Awaited<ReturnType<typeof fetchPresentations>>;

export function PresentationExamples() {
  const [examples, setExamples] = useState(examplePrompts.slice(0, 6));
  const { setNumSlides, setLanguage, setPageStyle, setPresentationInput } =
    usePresentationState();
  const locale = useLocale();
  const t = useTranslations("dashboard");

  // Use useQuery to subscribe to the same data as RecentPresentations
  const { data: presentationsData } = useQuery({
    queryKey: ["presentations-all"], // Match the key exactly
    // No queryFn needed as it will use the cache
    queryFn: () => {
      return { pages: [] as Presentation[] };
    },
    enabled: true,
  });

  if (
    (presentationsData as InfiniteData<Presentation>)?.pages[0]?.items?.length
  )
    return null;

  const handleExampleClick = (example: ExamplePrompt) => {
    // 根据当前语言环境选择对应的标题
    const title = locale === "zh" ? example.title.zh : example.title.en;
    setPresentationInput(title);
    setNumSlides(example.slides);
    setLanguage(example.lang);
    setPageStyle(example.style);
  };

  const handleShuffle = () => {
    const shuffled = [...examplePrompts]
      .sort(() => Math.random() - 0.5)
      .slice(0, 6);
    setExamples(shuffled);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400">
          {t("examples.title")}
        </h3>
        <Button
          variant="outline"
          size="sm"
          onClick={handleShuffle}
          className="gap-2"
        >
          <Shuffle className="h-4 w-4" />
          {t("examples.shuffle")}
        </Button>
      </div>

      <div className="grid grid-cols-3 gap-4">
        {examples.map((example) => (
          <button
            key={example.id}
            onClick={() => handleExampleClick(example)}
            className="group flex items-center gap-3 rounded-lg border bg-card p-4 text-left transition-all hover:border-primary hover:bg-accent hover:shadow-sm"
          >
            <div
              className="rounded-lg p-2"
              style={{
                background: example.color.background,
                color: example.color.color,
              }}
            >
              <span className="text-lg">{example.icon}</span>
            </div>
            <span className="line-clamp-2 flex-1 text-sm font-medium text-card-foreground group-hover:text-accent-foreground">
              {locale === "zh" ? example.title.zh : example.title.en}
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}
