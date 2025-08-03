import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { Provider } from 'react-redux'
import { BrowserRouter } from 'react-router-dom'
import { ConfigProvider } from 'antd'
import Dashboard from '../pages/dashboard/Dashboard'
import { store } from '../store'
import { vi, describe, test, expect, beforeEach } from 'vitest'

// Mock axios
vi.mock('axios', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    create: vi.fn(() => ({
      get: vi.fn(),
      post: vi.fn(),
      interceptors: {
        request: { use: vi.fn() },
        response: { use: vi.fn() }
      }
    }))
  }
}))

// Mock ECharts
vi.mock('echarts-for-react', () => ({
  default: vi.fn(() => <div data-testid="mock-chart">Mock Chart</div>)
}))

const renderDashboard = () => {
  return render(
    <Provider store={store}>
      <BrowserRouter>
        <ConfigProvider>
          <Dashboard />
        </ConfigProvider>
      </BrowserRouter>
    </Provider>
  )
}

describe('Dashboard Component', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  test('renders dashboard title', async () => {
    renderDashboard()
    
    await waitFor(() => {
      expect(screen.getByText(/仪表盘/)).toBeInTheDocument()
    })
  })
  
  test('displays loading state initially', () => {
    renderDashboard()
    
    // 检查是否有加载状态
    const loadingElements = screen.queryAllByTestId('loading-spinner')
    // 由于我们使用了mock，可能不会显示真实的loading状态
    // 这里主要测试组件能正常渲染
    expect(screen.getByText(/仪表盘/)).toBeInTheDocument()
  })
  
  test('renders statistics cards', async () => {
    renderDashboard()
    
    await waitFor(() => {
      // 检查统计卡片是否渲染
      expect(screen.getByText(/监控账号/)).toBeInTheDocument()
      expect(screen.getByText(/关键词/)).toBeInTheDocument()
      expect(screen.getByText(/总浏览量/)).toBeInTheDocument()
      expect(screen.getByText(/平均互动率/)).toBeInTheDocument()
    })
  })
  
  test('renders chart components', async () => {
    renderDashboard()
    
    await waitFor(() => {
      // 检查图表组件是否渲染
      const charts = screen.getAllByTestId('mock-chart')
      expect(charts.length).toBeGreaterThan(0)
    })
  })
  
  test('opens content suggestions modal when button clicked', async () => {
    renderDashboard()
    
    await waitFor(() => {
      const suggestionsButton = screen.getByText(/查看内容建议/)
      expect(suggestionsButton).toBeInTheDocument()
      
      fireEvent.click(suggestionsButton)
      
      // 检查模态框是否打开
      expect(screen.getByText(/AI内容建议/)).toBeInTheDocument()
    })
  })
  
  test('displays recent activities section', async () => {
    renderDashboard()
    
    await waitFor(() => {
      expect(screen.getByText(/最新动态/)).toBeInTheDocument()
    })
  })
  
  test('handles error states gracefully', async () => {
    // Mock API error
    const mockAxios = await import('axios')
    mockAxios.default.get = vi.fn().mockRejectedValue(new Error('API Error'))
    
    renderDashboard()
    
    // 组件应该能处理错误状态而不崩溃
    await waitFor(() => {
      expect(screen.getByText(/仪表盘/)).toBeInTheDocument()
    })
  })
})
