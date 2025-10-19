// 地图相关配置（替代amap.config.ts）

// 项目类型颜色配置
export const PROJECT_TYPE_COLORS = {
  startup: '#3B82F6',
  tech: '#3B82F6',
  environment: '#10B981',
  education: '#EF4444',
  health: '#EC4899',
  finance: '#F59E0B',
  social: '#8B5CF6',
  culture: '#F97316',
  other: '#6B7280',
  default: '#6B7280' // 添加默认颜色
} as const;

// 地图主题配置（简化版）
export const STARTUP_MAP_THEMES = {
  startup_minimal: {
    name: '极简风格',
    description: '简洁的地图样式，突出项目标记',
    style: 'light'
  },
  startup_dark: {
    name: '深色主题',
    description: '深色背景，适合夜间使用',
    style: 'dark'
  }
} as const;

// 项目标记样式配置
export const PROJECT_MARKER_STYLE = {
  size: { width: 48, height: 48 },
  borderWidth: 3,
  borderColor: '#ffffff',
  borderRadius: '50%',
  boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
  normal: {
    icon: '🚀', // 默认图标
    size: { width: 48, height: 48 }
  }
} as const;

// 默认地图选项
export const DEFAULT_MAP_OPTIONS = {
  center: [39.9042, 116.4074] as [number, number], // 北京
  zoom: 11,
  minZoom: 8,
  maxZoom: 18
} as const;

// 缩放级别样式配置（兼容性）
export const ZOOM_LEVEL_STYLES = {
  macro: { style: [] },
  city: { style: [] },
  district: { style: [] },
  street: { style: [] }
} as const;

// 智能显示配置（兼容性）
export const SMART_DISPLAY_CONFIG = {
  zoomThresholds: {
    showHeatmap: 8,
    showClusters: 12,
    showDetails: 15
  },
  densityThresholds: {
    sparse: 10,
    normal: 50,
    dense: 100
  }
} as const;

// 项目密度配置（兼容性）
export const PROJECT_DENSITY_CONFIG = {
  sparse: { maxMarkers: 10 },
  normal: { maxMarkers: 50 },
  dense: { maxMarkers: 100 },
  crowded: { maxMarkers: 200 }
} as const;

// 类型定义（兼容性）
export type MapTheme = keyof typeof STARTUP_MAP_THEMES;
export type ZoomLevelStyle = keyof typeof ZOOM_LEVEL_STYLES;
export type SmartDisplayConfig = typeof SMART_DISPLAY_CONFIG;

// 由于已经切换到Leaflet，这个函数不再需要，但保留接口兼容性
export const loadAMapScript = async (): Promise<void> => {
  console.warn('loadAMapScript is deprecated. Using Leaflet instead.');
  return Promise.resolve();
};