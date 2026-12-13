import './App.css'
import {
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query'
import ProductEventable from './features/product-event/product-event-table'
import ChangeDataTable from './features/change-database-management/change-data-table'
import Metrics from './features/metrics/metrics'
import { Button } from '@components/ui/button'
import { ExternalLink } from "lucide-react";


const queryClient = new QueryClient()

function App() {

  return (
    <QueryClientProvider client={queryClient}>
      <div className="w-full h-full mt-[120px]">
        <div>
          Sử dụng locust để spike test (chỉ cần ấn start):
        </div>
        <Button
          variant="outline"
          size="lg"
          className="bg-green-300"
          onClick={() =>
            window.open("http://localhost:8089", "_blank", "noopener,noreferrer")
          }
        >
          Mở Locust UI
          <ExternalLink className="ml-2 h-4 w-4" />
        </Button>
        <Metrics></Metrics>
        <div className='text-3xl mt-7 mb-2 text-left'>Event change in vietful inventory service</div>
        <ProductEventable></ProductEventable>
        <div className='text-3xl mt-7 mb-2 text-left'>Event saved in change database</div>
        <ChangeDataTable></ChangeDataTable>
      </div>
    </QueryClientProvider>

  )
}

export default App
