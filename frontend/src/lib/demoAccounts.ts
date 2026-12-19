import type { UserRole } from "@/contexts/RoleContext";

// Public demo logins, also listed in the README. Never put real accounts here.
export const DEMO_PASSWORD = "password123";

export const DEMO_ACCOUNTS: Record<UserRole, { label: string; email: string }> = {
  caregiver: { label: "Caregiver", email: "sarah@example.com" },
  supervisor: { label: "Supervisor", email: "michael@example.com" },
  family: { label: "Family", email: "emily@example.com" },
};
