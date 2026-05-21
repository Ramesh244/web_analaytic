import { create } from "zustand";
import { setAccessToken } from "@/lib/api";

interface User {
  id: string;
  email: string;
  full_name: string | null;
}

interface AuthState {
  user: User | null;
  token: string | null;
  setAuth: (user: User, token: string) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  setAuth: (user, token) => {
    setAccessToken(token);
    set({ user, token });
  },
  logout: () => {
    setAccessToken(null);
    set({ user: null, token: null });
  },
}));