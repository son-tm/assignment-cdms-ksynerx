
import fetchProductEvents, { type ChangeEventStatus, type ProductEventFilterParams } from "@services/queries/get-product-events";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@components/ui/table"
import { cn } from "cn";
import { fetchChangeDataFromCDMS } from "@services/queries/get-change-data";



function getTimeDifferenceInSeconds(
  iso1: string,
  iso2: string
): number {
  const time1 = Date.parse(iso1);
  const time2 = Date.parse(iso2);

  if (Number.isNaN(time1) || Number.isNaN(time2)) {
    throw new Error("Invalid ISO date string");
  }

  return Math.abs(time1 - time2) / 1000;
}

const ChangeDat = () => {

  const params: ProductEventFilterParams = {
    page_index: 0,
    page_size: 10,
  }
  const query = useQuery({
    queryKey: ['fetchChangeDataFromCDMS'],
    queryFn: () => fetchChangeDataFromCDMS(params),
    placeholderData: keepPreviousData,
    refetchInterval: 2000,
  });
  return <div>
    <Table>
      <TableCaption>List of change event in products table</TableCaption>
      <TableHeader>
        <TableRow>
          <TableHead>Event id</TableHead>
          <TableHead>Payload</TableHead>
          <TableHead>Operation</TableHead>
          <TableHead className="text-right">Processing time</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {
          query.status == "success" ?
            query.data?.map((event) =>
              <TableRow key={event.source_event_id}>
                <TableCell className="font-medium text-left">{event.source_event_id}</TableCell>
                <TableCell className={cn("text-left")}>
                  <pre className="text-xs bg-gray-100 p-2 rounded-md overflow-auto max-w-[400px] max-h-[200px]">
                    {JSON.stringify(event.delta_payload, null, 2)}
                  </pre>
                </TableCell>
                <TableCell className="text-left">{event.operation}</TableCell>
                <TableCell className="text-right">{getTimeDifferenceInSeconds(event.occurred_at, event.recorded_at)}</TableCell>
              </TableRow>)
            : <TableRow>
              <TableCell
                colSpan={9}
                className="h-24 text-center text-red-600"
              >
                Không thể kết nối tới api event
              </TableCell>
            </TableRow>

        }

      </TableBody>
    </Table>
  </div>
}

export default ChangeDat