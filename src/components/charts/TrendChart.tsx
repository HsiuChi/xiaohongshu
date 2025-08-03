import React, { useEffect, useRef } from 'react';
import * as echarts from 'echarts/core';
import {
  LineChart,
  LineSeriesOption
} from 'echarts/charts';
import {
  GridComponent,
  TooltipComponent,
  TitleComponent,
  GridComponentOption,
  TooltipComponentOption,
  TitleComponentOption
} from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import './Chart.less';

// 注册必需的组件
echarts.use([
  LineChart,
  GridComponent,
  TooltipComponent,
  TitleComponent,
  CanvasRenderer
]);

// 定义类型
type ECOption = echarts.ComposeOption<
  | LineSeriesOption
  | GridComponentOption
  | TooltipComponentOption
  | TitleComponentOption
>;

// 定义数据点接口
export interface DataPoint {
  date: string;
  value: number;
}

interface TrendChartProps {
  data: DataPoint[];
  height?: number;
  title?: string;
  color?: string;
  showTooltip?: boolean;
  areaStyle?: boolean;
  smooth?: boolean;
}

const TrendChart: React.FC<TrendChartProps> = ({
  data,
  height = 300,
  title,
  color = '#1890ff',
  showTooltip = true,
  areaStyle = true,
  smooth = true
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
      const xAxisData = data.map(item => item.date);
      const seriesData = data.map(item => item.value);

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
        grid: {
          top: title ? 40 : 10,
          right: 5,
          bottom: 5,
          left: 5,
          containLabel: false
        },
        xAxis: {
          type: 'category',
          data: xAxisData,
          show: false,
          boundaryGap: false
        },
        yAxis: {
          type: 'value',
          show: false,
          splitLine: { show: false }
        },
        tooltip: {
          trigger: 'axis',
          show: showTooltip,
          formatter: (params: any) => {
            const dataIndex = params[0].dataIndex;
            const date = data[dataIndex].date;
            const value = data[dataIndex].value;
            return `${date}: ${value}`;
          }
        },
        series: [
          {
            data: seriesData,
            type: 'line',
            smooth: smooth,
            symbol: 'none',
            lineStyle: {
              color: color,
              width: 2
            },
            areaStyle: areaStyle ? {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: echarts.color.lift(color, 0.2) },
                { offset: 1, color: echarts.color.lift(color, 0.8) }
              ])
            } : undefined
          }
        ]
      };

      // 设置配置项
      chartInstance.current.setOption(options);
      
      // 响应窗口大小变化
      window.addEventListener('resize', () => {
        chartInstance.current?.resize();
      });
    }
  }, [data, height, title, color, showTooltip, areaStyle, smooth]);

  return (
    <div 
      ref={chartRef} 
      className="trend-chart" 
      style={{ height: `${height}px`, width: '100%' }}
    />
  );
};

export default TrendChart; 