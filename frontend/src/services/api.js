
import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

export const checkBackend = async () => {
  const response = await API.get("/api/health");
  return response.data;
};

export const getNeighbourhoods = async () => {
  const response = await API.get("/api/neighbourhoods");
  return response.data.neighbourhoods;
};

export const predictNoShow = async (appointmentData) => {
  const response = await API.post(
    "/api/predict",
    appointmentData
  );
  return response.data;
};

export default API;
