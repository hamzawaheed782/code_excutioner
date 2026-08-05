import axiosClient from "./axiosClient";

export const register = (data) => axiosClient.post("/auth/register", data).then((res) => res.data);
export const login = (data) => axiosClient.post("/auth/login", data).then((res) => res.data);
export const logout = () => axiosClient.post("/auth/logout").then((res) => res.data);
export const getMe = () => axiosClient.get("/auth/me").then((res) => res.data);
export const googleLoginUrl = `${import.meta.env.VITE_API_BASE_URL}/auth/google`;
