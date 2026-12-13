import axios from "axios";

const cdmsApiClient = axios.create({
  baseURL: "http://localhost:8080",
});

export interface CdmsMetrics {
  total_duplicated: number;
  duplicate_rate_pct: number;
  total_received: number;
  total_inserted: number;
}



export async function fetchCdmsMetrics(): Promise<CdmsMetrics> {
  const { data } = await cdmsApiClient.get<CdmsMetrics>(
    "/api/v1/change-logs/metrics",
    {
      headers: {
        accept: "*/*",
      },
    }
  );
  return data;
}

