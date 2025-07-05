import { PresentationControls } from "../dashboard/PresentationControls";
import { ModelSelector } from "./ModelSelector";

export function Header() {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <span className="text-sm text-foreground">Prompt</span>
        <div className="flex items-center gap-4">
          <ModelSelector shouldShowLabel={false} />
          <PresentationControls shouldShowLabel={false} />
        </div>
      </div>
    </div>
  );
}
