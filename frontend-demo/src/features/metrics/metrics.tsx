
  
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fetchInventoryMetrics } from "@services/queries/get-inventory-metrics";
import { fetchCdmsMetrics } from "@services/queries/get-cdms-metrics";




const Metrics = () => {


  const inventoryMetricsQuery = useQuery({
    queryKey: ['fetchInventoryMetrics'],
    queryFn: fetchInventoryMetrics,
    placeholderData: keepPreviousData,
    refetchInterval: 1000,
  });
  const cdmsMetricsQuery = useQuery({
    queryKey: ['fetchCdmsMetrics'],
    queryFn: fetchCdmsMetrics,
    placeholderData: keepPreviousData,
    refetchInterval: 1000,
  });
  return <div>
      <div className="text-3xl mt-7 mb-2 text-left">Metric for inventory service:</div>
      <div className="flex gap-3 mb-3">
        {inventoryMetricsQuery.status == "success" ? <>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1">
            <div>In flight:</div>
            <div>{inventoryMetricsQuery.data.in_flight}</div>
          </div>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1">
            <div>Peak in flight:</div>
            <div>{inventoryMetricsQuery.data.peak_in_flight}</div>
          </div>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1">
            <div>Average response in ms:</div>
            <div>{inventoryMetricsQuery.data.avg_response_ms}</div>
          </div>
        </>:<>
        
        </>}
      </div>
      <div className="flex gap-3 mb-3">
        {inventoryMetricsQuery.status == "success" ? <>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1">
            <div>Total event:</div>
            <div>{inventoryMetricsQuery.data.total}</div>
          </div>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1 bg-amber-100">
            <div>Pending:</div>
            <div>{inventoryMetricsQuery.data.by_status.PENDING || 0}</div>
          </div>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1 bg-blue-200">
            <div>Processing:</div>
            <div>{inventoryMetricsQuery.data.by_status.PROCESSING || 0}</div>
          </div>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1 bg-green-200">
            <div>Processed:</div>
            <div>{inventoryMetricsQuery.data.by_status.PROCESSED || 0}</div>
          </div>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1 bg-red-100">
            <div>Failed:</div>
            <div>{inventoryMetricsQuery.data.by_status.FAILED || 0}</div>
          </div>

        </>:<>
        <div>No data</div>
        </>}
      </div>
      <div className="text-3xl mt-7 mb-2 text-left">Metric for CDMS service:</div>
       <div className="flex gap-3 mb-3">
        {cdmsMetricsQuery.status == "success" ? <>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1">
            <div>Total received:</div>
            <div>{cdmsMetricsQuery.data.total_received}</div>
          </div>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1">
            <div>Total inserted:</div>
            <div>{cdmsMetricsQuery.data.total_inserted || 0}</div>
          </div>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1">
            <div>Total duplicate aborted:</div>
            <div>{cdmsMetricsQuery.data.total_duplicated || 0}</div>
          </div>
          <div className="flex flex-col flex-1 border-2 p-2 gap-1">
            <div>Duplicate percentage:</div>
            <div>{cdmsMetricsQuery.data.duplicate_rate_pct || 0}%</div>
          </div>

        </>:<>
          No Data
        </>}
      </div>
  </div>
}

export default Metrics