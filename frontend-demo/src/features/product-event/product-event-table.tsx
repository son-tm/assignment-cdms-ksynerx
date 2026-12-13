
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



const STATUS_STYLE: Record<ChangeEventStatus, string> = {
  PENDING: "bg-yellow-100 text-yellow-800 hover:bg-yellow-100",
  PROCESSING: "bg-blue-100 text-blue-800 hover:bg-blue-100",
  PROCESSED: "bg-green-100 text-green-800 hover:bg-green-100",
  FAILED: "bg-red-100 text-red-800 hover:bg-red-100",
};

const ProductEventable = () => {

  const params: ProductEventFilterParams = {
    event_status: ["PENDING", "PROCESSING", "PROCESSED", "FAILED"],
    page_index: 0,
    page_size: 10,
  }
  const query = useQuery({
    queryKey: ['fetchProductEvents'],
    queryFn: () => fetchProductEvents(params),
    placeholderData: keepPreviousData,
    refetchInterval: 1000,
  });
  return <div>
    <Table>
      <TableCaption>List of change event in products table</TableCaption>
      <TableHeader>
        <TableRow>
          <TableHead>Event id</TableHead>
          <TableHead>Status</TableHead>
          <TableHead>Event type</TableHead>
          <TableHead className="text-right">Retry count</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {
          query.status == "success" ?
            query.data?.map((event) =>
              <TableRow key={event.event_id}>
                <TableCell className="font-medium text-left">{event.event_id}</TableCell>
                <TableCell className={cn(STATUS_STYLE[event.status],"text-left")}>{event.status
                  }</TableCell>
                <TableCell className="text-left">{event.event_type}</TableCell>
                <TableCell className="text-right">{event.retry_count}</TableCell>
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

export default ProductEventable