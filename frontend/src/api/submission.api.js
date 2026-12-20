import axiosClient from "./axiosClient";

export const runCode = (data) => axiosClient.post("/submissions/run", data).then((res) => res.data);
export const listSubmissions = () => axiosClient.get("/submissions").then((res) => res.data);
export const getSubmission = (id) => axiosClient.get(`/submissions/${id}`).then((res) => res.data);

// Bulk delete — ids is an array of submission _id strings.
// Axios requires { data: { ids } } for DELETE requests with a body.
export const deleteSubmissions = (ids) =>
  axiosClient.delete("/submissions", { data: { ids } }).then((res) => res.data);
