import './App.css'
import {
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query'
import ProductEventable from './features/product-event/product-event-table'
import ChangeDataTable from './features/change-database-management/change-data-table'

const queryClient = new QueryClient()

function App() {

  return (
    <QueryClientProvider client={queryClient}>

      <div className="w-full h-full mt-[120px]">
        <div className='text-3xl mt-7 mb-2 text-left'>Event change in vietful inventory service</div>
        <ProductEventable></ProductEventable>
        <div className='text-3xl mt-7 mb-2 text-left'>Event saved in change database</div>
        <ChangeDataTable></ChangeDataTable>
      </div>
    </QueryClientProvider>

  )
}

export default App
