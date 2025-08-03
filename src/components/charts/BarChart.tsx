import React, { useEffect, useRef } from 'react';
import * as echarts from 'echarts/core';
import {
  BarChart as EChartsBar,
  BarSeriesOption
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
  EChartsBar,
  GridComponent,
  TooltipComponent,
  TitleComponent,
  LegendComponent,
  CanvasRenderer
]);

// 定义类型
type ECOption = echarts.ComposeOption<
  | BarSeriesOption
  | GridComponentOption
  | TooltipComponentOption
  | TitleComponentOption
  | LegendComponentOption
>;

// 定义数据项接口
export interface BarDataItem {
  name: string;
  value: number;
  itemStyle?: {
    color?: string;
  };
}

export interface BarSeriesItem {
  name: string;
  data: number[];
  color?: string;
}

interface BarChartProps {
  xAxisData: string[];
  series: BarSeriesItem[];
  height?: number;
  title?: string;
  horizontal?: boolean;
  showLegend?: boolean;
  stack?: boolean;
  yAxisName?: string;
  xAxisName?: string;
}

const BarChart: React.FC<BarChartProps> = ({
  xAxisData,
  series,
  height = 300,
  title,
  horizontal = false,
  showLegend = true,
  stack = false,
  yAxisName,
  xAxisName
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
    if (chartInstance.current && xAxisData && series && series.length > 0) {
      // 自定义颜色
      const defaultColors = [
        '#1890ff', '#52c41a', '#faad14', '#f5222d', 
        '#722ed1', '#13c2c2', '#fa8c16', '#eb2f96'
      ];
      
      // 处理系列数据
      const seriesData = series.map((item, index) => ({
        name: item.name,
        type: 'bar',
        data: item.data,
        stack: stack ? 'total' : undefined,
        color: item.color || defaultColors[index % defaultColors.length],
        emphasis: {
          focus: 'series'
        },
        label: {
          show: false,
          position: 'top'
        }
      }));
      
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
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        legend: showLegend ? {
          type: 'scroll',
          orient: 'horizontal',
          bottom: 10,
          data: series.map(item => item.name)
        } : undefined,
        grid: {
          left: '3%',
          right: '4%',
          bottom: showLegend ? '15%' : '3%',
          top: title ? '15%' : '3%',
          containLabel: true
        },
        xAxis: horizontal ? {
          type: 'value',
          name: xAxisName,
          nameLocation: 'middle',
          nameGap: 30
        } : {
          type: 'category',
          data: xAxisData,
          name: xAxisName,
          nameLocation: 'middle',
          nameGap: 30,
          axisLabel: {
            interval: 0,
            rotate: xAxisData.length > 10 ? 45 : 0
          }
        },
        yAxis: horizontal ? {
          type: 'category',
          data: xAxisData,
          name: yAxisName,
          nameLocation: 'middle',
          nameGap: 50,
          axisLabel: {
            interval: 0
          }
        } : {
          type: 'value',
          name: yAxisName,
          nameLocation: 'middle',
          nameGap: 50
        },
        series: seriesData
      };

      // 设置配置项
      chartInstance.current.setOption(options);
      
      // 响应窗口大小变化
      window.addEventListener('resize', () => {
        chartInstance.current?.resize();
      });
    }
  }, [xAxisData, series, height, title, horizontal, showLegend, stack, yAxisName, xAxisName]);

  return (
    <div className="chart-container">
      <div 
        ref={chartRef} 
        style={{ height: `${height}px`, width: '100%' }}
      />
    </div>
  );
};

export default BarChart; 