import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { toast } from "sonner";
import { apiFetch, clearToken, getToken, SESSION_EXPIRED_EVENT, setToken } from "@/lib/api";
import { DEMO_ACCOUNTS, DEMO_PASSWORD } from "@/lib/demoAccounts";

export type UserRole = "caregiver" | "supervisor" | "family";

interface User {
  id: string;
  name: string;
  role: UserRole;
}

interface RoleContextType {
  isLoggedIn: boolean;
  role: UserRole;
  /** The server decides the role, so this logs in as the demo account with that role. */
  setRole: (role: UserRole) => void;
  userName: string;
  userId: string;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const RoleContext = createContext<RoleContextType>({
  isLoggedIn: false,
  role: "caregiver",
  setRole: () => {},
  userName: "",
  userId: "",
  loading: false,
  login: async () => {},
  logout: () => {},
});

export const RoleProvider = ({ children }: { children: React.ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const handleExpired = () => setUser(null);
    window.addEventListener(SESSION_EXPIRED_EVENT, handleExpired);
    return () => window.removeEventListener(SESSION_EXPIRED_EVENT, handleExpired);
  }, []);

  useEffect(() => {
    // Restore the session after a page reload
    const fetchCurrentUser = async () => {
      if (!getToken()) {
        setLoading(false);
        return;
      }
      try {
        const response = await apiFetch("/auth/current-user");
        setUser(await response.json());
      } catch (error) {
        console.error("Failed to fetch current user:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchCurrentUser();
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const response = await fetch("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    if (!response.ok) {
      throw new Error(
        response.status === 401 ? "Invalid email or password" : "Login failed. Please try again.",
      );
    }
    const result: { token: string; user: User } = await response.json();
    setToken(result.token);
    setUser(result.user);
  }, []);

  const logout = useCallback(() => {
    clearToken();
    setUser(null);
  }, []);

  const setRole = useCallback(
    (role: UserRole) => {
      login(DEMO_ACCOUNTS[role].email, DEMO_PASSWORD).catch((error) => {
        console.error("Failed to switch demo account:", error);
        toast.error("Could not switch demo account");
      });
    },
    [login],
  );

  return (
    <RoleContext.Provider
      value={{
        isLoggedIn: user !== null,
        role: user?.role ?? "caregiver",
        setRole,
        userName: user?.name ?? "",
        userId: user?.id ?? "",
        loading,
        login,
        logout,
      }}
    >
      {children}
    </RoleContext.Provider>
  );
};

export const useRole = () => useContext(RoleContext);
