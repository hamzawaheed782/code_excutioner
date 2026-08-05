import axios from "axios";

// DEVELOPER: set VITE_API_BASE_URL in frontend/.env
const axiosClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  withCredentials: true,
});

export default axiosClient;
