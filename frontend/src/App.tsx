import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import { RoleProvider, useRole } from "@/contexts/RoleContext";
import Index from "./pages/Index.tsx";
import Alerts from "./pages/Alerts.tsx";
import Activity from "./pages/Activity.tsx";
import Settings from "./pages/Settings.tsx";
import Login from "./pages/Login.tsx";
import NotFound from "./pages/NotFound.tsx";

const queryClient = new QueryClient();

const AppRoutes = () => {
  const { isLoggedIn, loading, userId } = useRole();

  if (loading) {
    return <div className="p-6 text-center">Loading...</div>;
  }
  if (!isLoggedIn) {
    return <Login />;
  }

  // The key remounts every page when the account changes, so no data carries over.
  return (
    <BrowserRouter key={userId}>
      <Routes>
        <Route path="/" element={<Index />} />
        <Route path="/alerts" element={<Alerts />} />
        <Route path="/activity" element={<Activity />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="*" element={<NotFound />} />
      </Routes>
    </BrowserRouter>
  );
};

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <RoleProvider>
        <AppRoutes />
      </RoleProvider>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
