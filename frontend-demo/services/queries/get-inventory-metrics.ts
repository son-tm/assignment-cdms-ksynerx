import axios from "axios";

const apiClient = axios.create({
  baseURL: "http://localhost:8000",
});

export type OutboxStatus = "PENDING" | "PROCESSING" | "PROCESSED" | "FAILED";

export interface InventoryMetrics {
  in_flight: number;
  peak_in_flight: number;
  total_requests: number;
  avg_response_ms: number;
  total: number;
  by_status: Partial<Record<OutboxStatus, number>>;
}



export async function fetchInventoryMetrics(): Promise<InventoryMetrics> {
  const { data } = await apiClient.get<InventoryMetrics>("/metrics", {
    headers: {
      accept: "*/*",
    },
  });
  return data;
}
