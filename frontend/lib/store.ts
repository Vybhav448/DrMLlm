// Zustand store for global state
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface Tenant {
  id: string;
  name: string;
  slug: string;
}

interface User {
  id: string;
  email: string;
  username: string;
}

interface AppState {
  // Tenant management
  currentTenant: Tenant | null;
  tenants: Tenant[];
  setCurrentTenant: (tenant: Tenant | null) => void;
  setTenants: (tenants: Tenant[]) => void;

  // User management
  user: User | null;
  setUser: (user: User | null) => void;

  // Auth
  isAuthenticated: boolean;
  setAuthenticated: (auth: boolean) => void;
}

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      currentTenant: null,
      tenants: [],
      setCurrentTenant: (tenant) => set({ currentTenant: tenant }),
      setTenants: (tenants) => set({ tenants }),

      user: null,
      setUser: (user) => set({ user }),

      isAuthenticated: false,
      setAuthenticated: (auth) => set({ isAuthenticated: auth }),
    }),
    {
      name: 'drmlm-store',
    }
  )
);
