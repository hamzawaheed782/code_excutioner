import { createContext, useContext, useEffect, useState } from "react";
import * as authApi from "../api/auth.api";

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    authApi
      .getMe()
      .then((res) => {
        console.info("[AUTH]", "Existing session found", res.data);
        setUser(res.data);
      })
      .catch(() => {
        console.warn("[AUTH]", "No valid session");
        localStorage.removeItem("token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const login = async (credentials) => {
    const res = await authApi.login(credentials);
    if (res.token) {
      localStorage.setItem("token", res.token);
    }
    console.info("[AUTH]", "Updating authenticated user state", res.data);
    setUser(res.data);
    return res;
  };

  const register = async (details) => {
    const res = await authApi.register(details);
    if (res.token) {
      localStorage.setItem("token", res.token);
    }
    setUser(res.data);
    return res;
  };

  const logout = async () => {
    try {
      await authApi.logout();
    } catch (_e) {
      // ignore
    }
    localStorage.removeItem("token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>{children}</AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
