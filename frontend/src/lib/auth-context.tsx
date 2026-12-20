"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiFetch, clearTokens, getStoredAccessToken, getStoredRefreshToken, storeTokens } from "./api";
import type { User } from "./types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (email: string, fullName: string, password: string) => Promise<User>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<User | null>;
}

const AuthContext = createContext<AuthContextValue>({
  user: null,
  loading: true,
  login: async () => {
    throw new Error("Not initialized");
  },
  register: async () => {
    throw new Error("Not initialized");
  },
  logout: async () => {},
  refreshUser: async () => null,
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async (): Promise<User | null> => {
    const token = getStoredAccessToken();
    if (!token) {
      setUser(null);
      return null;
    }
    try {
      const me = await apiFetch<User>("/users/me", { auth: true });
      setUser(me);
      return me;
    } catch {
      const refresh = getStoredRefreshToken();
      if (refresh) {
        try {
          const data = await apiFetch<{ access_token: string; refresh_token: string; user: User }>(
            "/auth/refresh",
            { method: "POST", body: JSON.stringify({ refresh_token: refresh }) }
          );
          storeTokens(data.access_token, data.refresh_token);
          setUser(data.user);
          return data.user;
        } catch {
          clearTokens();
        }
      } else {
        clearTokens();
      }
      setUser(null);
      return null;
    }
  }, []);

  useEffect(() => {
    refreshUser().finally(() => setLoading(false));
  }, [refreshUser]);

  const login = async (email: string, password: string): Promise<User> => {
    const data = await apiFetch<{ access_token: string; refresh_token: string; user: User }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    storeTokens(data.access_token, data.refresh_token);
    setUser(data.user);
    return data.user;
  };

  const register = async (email: string, fullName: string, password: string): Promise<User> => {
    const data = await apiFetch<{ access_token: string; refresh_token: string; user: User }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, full_name: fullName, password }),
    });
    storeTokens(data.access_token, data.refresh_token);
    setUser(data.user);
    return data.user;
  };

  const logout = async () => {
    try {
      const refresh = getStoredRefreshToken();
      await apiFetch("/auth/logout", {
        method: "POST",
        body: JSON.stringify(refresh ? { refresh_token: refresh } : {}),
      });
    } catch {
      // ignore logout network errors
    } finally {
      clearTokens();
      setUser(null);
    }
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
