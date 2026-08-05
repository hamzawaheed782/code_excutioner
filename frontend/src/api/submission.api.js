import axiosClient from "./axiosClient";

export const runCode = (data) => axiosClient.post("/submissions/run", data).then((res) => res.data);
export const listSubmissions = () => axiosClient.get("/submissions").then((res) => res.data);
export const getSubmission = (id) => axiosClient.get(`/submissions/${id}`).then((res) => res.data);
