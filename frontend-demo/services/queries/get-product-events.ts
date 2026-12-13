import axios from "axios";

const apiClient = axios.create({
  baseURL: "http://localhost:8000",
  paramsSerializer: {
    indexes: null,
  },
});

export type ChangeEventStatus = "PENDING" | "PROCESSING" | "PROCESSED" | "FAILED";

export interface ProductEventFilterParams {
  event_status?: ChangeEventStatus[];
  from_date?: string;
  to_date?: string;
  page_index?: number;
  page_size?: number;
  mark_as_processing?: boolean;
}

export interface ProductOutboxEvent {
  event_id: number;
  aggregate_type: string;
  aggregate_id: number;
  event_type: string;
  payload: Record<string, unknown>;
  status: ChangeEventStatus;
  retry_count: number;
  last_error: string | null;
  created_at: string;
  processed_at: string | null;
}


export default async function fetchProductEvents(
  params: ProductEventFilterParams = {}
): Promise<ProductOutboxEvent[]> {
  const { data } = await apiClient.get("/api/v1/product-events/", {
    params: {
      event_status: params.event_status ?? ["PENDING"],
      from_date: params.from_date,
      to_date: params.to_date,
      page_index: params.page_index ?? 0,
      page_size: params.page_size ?? 100,
      mark_as_processing: params.mark_as_processing ?? false,
    },
  });
  return data.items;
}
