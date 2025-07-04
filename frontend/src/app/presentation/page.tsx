import { AuthGuard } from "@/components/auth/AuthGuard";
import { PresentationDashboard } from "@/components/presentation/dashboard/PresentationDashboard";

export default function page() {
  return (
    <AuthGuard>
      <PresentationDashboard />
    </AuthGuard>
  );
}
