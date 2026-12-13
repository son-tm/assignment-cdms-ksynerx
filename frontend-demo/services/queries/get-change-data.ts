import axios from "axios";

const apiClient = axios.create({
  baseURL: "http://localhost:8080",
  paramsSerializer: {
    indexes: null,
  },
});

export interface ChangeLogFilterParams {
  entity_type?: string;
  entity_id?: string[];
  from_date?: string;
  to_date?: string;
  page_index?: number;
  page_size?: number;
}

export interface DataChangeLog {
  change_id: number;
  source_service: string;
  source_event_id: string;
  entity_type: string;
  entity_id: string;
  operation: string;
  changed_fields: string[];
  delta_payload: object;
  occurred_at: string;
  recorded_at: string;
}

export async function fetchChangeDataFromCDMS(
  params: ChangeLogFilterParams = {}
): Promise<DataChangeLog[]> {
  const { data } = await apiClient.get("/api/v1/change-logs/", {
    params: {
      entity_type: params.entity_type || undefined,
      entity_id: params.entity_id?.length ? params.entity_id : undefined,
      from_date: params.from_date || undefined,
      to_date: params.to_date || undefined,
      page_index: params.page_index ?? 0,
      page_size: params.page_size ?? 10,
    },
  });
  console.log(data);
  return data.items;
}
