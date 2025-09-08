"use client";
import { useAuthStore } from "@/lib/auth/auth-store";
import { usePresentationState } from "@/states/presentation-state";
import { ChevronRight } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

// Import our new components
import SideBarDropdown from "@/components/auth/Dropdown";
import { Brain } from "@/components/ui/icons";
import { ThemeSelector } from "../theme/ThemeSelector";
import { ExportButton } from "./buttons/ExportButton";
import { PresentButton } from "./buttons/PresentButton";
import { SaveStatus } from "./buttons/SaveStatus";
import { ShareButton } from "./buttons/ShareButton";
import LanguageSelector from "@/components/ui/LanguageSelector";
import { ConnectionStatus } from "@/components/presentation/ConnectionStatus";

interface PresentationHeaderProps {
  title?: string;
}

export default function PresentationHeader({ title }: PresentationHeaderProps) {
  const { currentPresentationTitle, isPresenting, connectionState, streamProgress } = usePresentationState();
  const { isAuthenticated } = useAuthStore();
  const [presentationTitle, setPresentationTitle] =
    useState<string>("Presentation");
  const pathname = usePathname();

  // Check if we're on the generate/outline page
  const isPresentationPage = pathname?.includes("/presentation/");

  // Update title when it changes in the state
  useEffect(() => {
    if (currentPresentationTitle) {
      setPresentationTitle(currentPresentationTitle);
    } else if (title) {
      setPresentationTitle(title);
    }
  }, [currentPresentationTitle, title]);

  return (
    <header className="flex h-12 w-full items-center justify-between border-b border-accent bg-background px-4">
      {/* Left section with breadcrumb navigation */}
      <div className="flex items-center gap-2">
        <Link href="/" className="text-muted-foreground hover:text-foreground">
          <Brain className="h-5 w-5"></Brain>
        </Link>
        <ChevronRight className="h-4 w-4 text-muted-foreground" />
        <span className="font-medium">{presentationTitle}</span>
      </div>

      {/* Right section with actions */}
      <div className="flex items-center gap-2">
        {/* Connection status indicator */}
        <ConnectionStatus state={connectionState} progress={streamProgress} />

        {/* Language selector - Keep this on all pages */}
        <LanguageSelector />

        {/* Save status indicator */}
        <SaveStatus />

        {/* Theme selector - Only in presentation page, not outline, and only for authenticated users */}
        {isPresentationPage && isAuthenticated && <ThemeSelector />}

        {/* Share button - Only in presentation page, not outline, and only for authenticated users */}
        {isPresentationPage && !isPresenting && isAuthenticated && (
          <ShareButton />
        )}

        {/* Export button - Only in presentation page, not outline, and only for authenticated users */}
        {/* {isPresentationPage && !isPresenting && isAuthenticated && (
          <ExportButton />
        )} */}

        {/* Present button - Only in presentation page, not outline */}
        {isPresentationPage && <PresentButton />}

        {/* User profile dropdown - Keep this on all pages */}
        {!isPresenting && <SideBarDropdown />}
      </div>
    </header>
  );
}
