import React, { useEffect, useRef } from 'react';
import * as echarts from 'echarts/core';
import {
  PieChart as EChartsPie,
  PieSeriesOption
} from 'echarts/charts';
import {
  GridComponent,
  TooltipComponent,
  TitleComponent,
  LegendComponent,
  GridComponentOption,
  TooltipComponentOption,
  TitleComponentOption,
  LegendComponentOption
} from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import './Chart.less';

// 注册必需的组件
echarts.use([
  EChartsPie,
  GridComponent,
  TooltipComponent,
  TitleComponent,
  LegendComponent,
  CanvasRenderer
]);

// 定义类型
type ECOption = echarts.ComposeOption<
  | PieSeriesOption
  | GridComponentOption
  | TooltipComponentOption
  | TitleComponentOption
  | LegendComponentOption
>;

// 定义数据项接口
export interface PieDataItem {
  name: string;
  value: number;
  itemStyle?: {
    color?: string;
  };
}

interface PieChartProps {
  data: PieDataItem[];
  height?: number;
  title?: string;
  showLegend?: boolean;
  doughnut?: boolean;
  radius?: string | string[];
  center?: string[];
  showLabel?: boolean;
  totalValue?: number;
  totalLabel?: string;
}

const PieChart: React.FC<PieChartProps> = ({
  data,
  height = 300,
  title,
  showLegend = true,
  doughnut = false,
  radius = ['50%', '70%'],
  center = ['50%', '50%'],
  showLabel = true,
  totalValue,
  totalLabel
}) => {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);

  useEffect(() => {
    // 初始化图表
    if (chartRef.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    return () => {
      // 组件卸载时销毁图表
      if (chartInstance.current) {
        chartInstance.current.dispose();
        chartInstance.current = null;
      }
    };
  }, []);

  useEffect(() => {
    if (chartInstance.current && data && data.length > 0) {
      // 自定义颜色
      const defaultColors = [
        '#1890ff', '#52c41a', '#faad14', '#f5222d', 
        '#722ed1', '#13c2c2', '#fa8c16', '#eb2f96'
      ];
      
      // 图表配置
      const options: ECOption = {
        title: title ? {
          text: title,
          left: 'center',
          textStyle: {
            fontSize: 14,
            fontWeight: 'normal'
          }
        } : undefined,
        tooltip: {
          trigger: 'item',
          formatter: '{b}: {c} ({d}%)'
        },
        legend: showLegend ? {
          type: 'scroll',
          orient: 'horizontal',
          bottom: 10,
          icon: 'circle',
          data: data.map(item => item.name)
        } : undefined,
        series: [
          {
            name: title || '',
            type: 'pie',
            radius: doughnut ? radius : '70%',
            center: center,
            data: data,
            itemStyle: {
              borderRadius: 4,
              borderColor: '#fff',
              borderWidth: 2
            },
            label: showLabel ? {
              show: true,
              formatter: '{b}: {d}%'
            } : {
              show: false
            },
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            }
          }
        ],
        color: defaultColors
      };

      // 设置配置项
      chartInstance.current.setOption(options);
      
      // 响应窗口大小变化
      window.addEventListener('resize', () => {
        chartInstance.current?.resize();
      });
    }
  }, [data, height, title, showLegend, doughnut, radius, center, showLabel]);

  return (
    <div className="pie-chart">
      <div 
        ref={chartRef} 
        style={{ height: `${height}px`, width: '100%' }}
      />
      
      {doughnut && totalValue !== undefined && (
        <div className="pie-center-text">
          <div className="total-value">{totalValue}</div>
          {totalLabel && <div className="total-label">{totalLabel}</div>}
        </div>
      )}
    </div>
  );
};

export default PieChart; 