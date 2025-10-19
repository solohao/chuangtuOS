import React, { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import * as L from 'leaflet'
import { ProjectWithLocation, GeoLocation, GeoBounds } from '../../types/geolocation.types'

// 导入Leaflet CSS
import 'leaflet/dist/leaflet.css'

// 修复Leaflet默认图标问题
delete (L.Icon.Default.prototype as any)._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
})

interface LeafletMapComponentProps {
  center?: [number, number];
  zoom?: number;
  className?: string;
  style?: React.CSSProperties;
  projects?: ProjectWithLocation[];
  onMarkerClick?: (project: ProjectWithLocation) => void;
  onMapBoundsChange?: (bounds: GeoBounds) => void;
  hoveredProjectId?: string | null;
  userLocation?: GeoLocation | null;
  loading?: boolean;
  onResetToDefault?: () => void;
  isUserCentered?: boolean;
}

const LeafletMapComponent: React.FC<LeafletMapComponentProps> = ({
  center,
  zoom,
  className = '',
  style = {},
  projects = [],
  onMarkerClick,
  onMapBoundsChange,
  hoveredProjectId,
  userLocation,
  loading: externalLoading = false,
  onResetToDefault,
  isUserCentered = false,
}) => {
  const navigate = useNavigate()
  const mapContainerRef = useRef<HTMLDivElement>(null)
  const mapInstanceRef = useRef<L.Map | null>(null)
  const markersRef = useRef<L.Marker[]>([])
  const userMarkerRef = useRef<L.Marker | null>(null)
  const isUserLocatingRef = useRef<boolean>(false)

  const [error, setError] = useState<string | null>(null)
  const [selectedProject, setSelectedProject] = useState<ProjectWithLocation | null>(null)
  const [popupPosition, setPopupPosition] = useState<{ x: number; y: number; placement: 'left' | 'right' | 'bottom' } | null>(null)

  const loading = externalLoading

  // 计算弹窗位置 - 简化版本
  const calculatePopupPosition = (project: ProjectWithLocation) => {
    if (!project.geolocation?.location || !mapInstanceRef.current || !mapContainerRef.current) {
      return null
    }

    const map = mapInstanceRef.current
    const container = mapContainerRef.current

    // 检查是否为移动端
    const isMobile = window.innerWidth <= 768

    try {
      // 获取项目在地图上的像素坐标
      const latLng = L.latLng(project.geolocation.location.latitude, project.geolocation.location.longitude)
      const point = map.latLngToContainerPoint(latLng)

      // 移动端使用底部弹出
      if (isMobile) {
        return { x: 0, y: 0, placement: 'bottom' as const }
      }

      // 获取容器尺寸
      const containerWidth = container.offsetWidth
      const containerHeight = container.offsetHeight

      // 弹窗尺寸
      const popupWidth = 280
      const popupHeight = 240
      const offset = 15
      const margin = 20

      // 简单而可靠的定位逻辑
      const x = Math.min(point.x + offset, containerWidth - popupWidth - margin)
      const y = Math.max(margin, Math.min(point.y - popupHeight / 2, containerHeight - popupHeight - margin))

      return { x, y, placement: 'right' as const }
    } catch (err) {
      console.warn('计算弹窗位置失败:', err)
      return null
    }
  }

  // 获取项目类型图标
  const getProjectIcon = (type: string) => {
    const iconMap: { [key: string]: string } = {
      startup: '🚀',
      tech: '💻',
      environment: '🌱',
      education: '📚',
      health: '🏥',
      finance: '💰',
      social: '👥',
      culture: '🎨',
      other: '⭐'
    }
    return iconMap[type] || '🚀'
  }

  // 获取项目类型颜色
  const getProjectColor = (type: string) => {
    const colorMap: { [key: string]: string } = {
      startup: '#3B82F6',
      tech: '#3B82F6',
      environment: '#10B981',
      education: '#EF4444',
      health: '#EC4899',
      finance: '#F59E0B',
      social: '#8B5CF6',
      culture: '#F97316',
      other: '#6B7280'
    }
    return colorMap[type] || '#3B82F6'
  }

  // 创建项目标记
  const createProjectMarker = (project: ProjectWithLocation): L.Marker | null => {
    if (!project.geolocation?.location) return null

    const { latitude, longitude } = project.geolocation.location
    const isHovered = project.id === hoveredProjectId
    const color = getProjectColor(project.type)
    const icon = getProjectIcon(project.type)

    const size = isHovered ? 52 : 48
    const iconSize = isHovered ? '22px' : '20px'

    const customIcon = L.divIcon({
      html: `
        <div class="project-marker-container" style="
          width: ${size}px;
          height: ${size}px;
          position: relative;
        ">
          <div class="project-marker-main" style="
            width: 100%;
            height: 100%;
            background: linear-gradient(135deg, ${color} 0%, ${color}dd 100%);
            border: 3px solid white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            font-size: ${iconSize};
            position: relative;
            z-index: 2;
            ${isHovered ? 'transform: scale(1.1);' : ''}
          ">
            ${icon}
          </div>
          <div class="project-marker-pulse" style="
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: ${color}40;
            border-radius: 50%;
            animation: ${isHovered ? 'pulse 2s infinite' : 'none'};
            z-index: 1;
          "></div>
        </div>
        <style>
          @keyframes pulse {
            0% { transform: scale(1); opacity: 0.6; }
            50% { transform: scale(1.2); opacity: 0.3; }
            100% { transform: scale(1.4); opacity: 0; }
          }
        </style>
      `,
      className: 'custom-marker',
      iconSize: [size, size],
      iconAnchor: [size / 2, size / 2]
    })

    const marker = L.marker([latitude, longitude], { icon: customIcon })

    marker.on('click', () => {
      const position = calculatePopupPosition(project)
      if (position) {
        setPopupPosition(position)
        setSelectedProject(project)
        if (onMarkerClick) {
          onMarkerClick(project)
        }
      }
    })

    marker.bindTooltip(project.title, {
      permanent: false,
      direction: 'top',
      offset: [0, -20],
      className: 'custom-tooltip'
    })

    return marker
  }

  // 创建用户位置标记
  const createUserMarker = (location: GeoLocation): L.Marker => {
    const customIcon = L.divIcon({
      html: `
        <div class="user-location-container" style="
          width: 24px;
          height: 24px;
          position: relative;
        ">
          <div class="user-location-main" style="
            width: 100%;
            height: 100%;
            background: linear-gradient(135deg, #EF4444 0%, #DC2626 100%);
            border: 3px solid white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
            z-index: 2;
          ">
            <div style="
              width: 8px;
              height: 8px;
              background: white;
              border-radius: 50%;
            "></div>
          </div>
          <div class="user-location-pulse" style="
            position: absolute;
            top: -3px;
            left: -3px;
            width: 30px;
            height: 30px;
            background: #EF444440;
            border-radius: 50%;
            animation: userPulse 3s infinite;
            z-index: 1;
          "></div>
        </div>
        <style>
          @keyframes userPulse {
            0% { transform: scale(0.8); opacity: 0.8; }
            50% { transform: scale(1.2); opacity: 0.4; }
            100% { transform: scale(1.6); opacity: 0; }
          }
        </style>
      `,
      className: 'user-marker',
      iconSize: [24, 24],
      iconAnchor: [12, 12]
    })

    const marker = L.marker([location.latitude, location.longitude], { icon: customIcon })
    marker.bindTooltip('我的位置', {
      permanent: false,
      direction: 'top',
      offset: [0, -10]
    })

    return marker
  }

  // 动态更新地图中心点
  useEffect(() => {
    const map = mapInstanceRef.current
    if (!map || !center) return

    try {
      if (!map.getContainer()) return
    } catch (err) {
      console.warn('地图容器无效:', err)
      return
    }

    isUserLocatingRef.current = true

    try {
      map.stop()
      map.flyTo(center, zoom || 13, {
        animate: true,
        duration: 1.5
      })

      const timer = setTimeout(() => {
        isUserLocatingRef.current = false
      }, 2000)

      return () => {
        clearTimeout(timer)
        isUserLocatingRef.current = false
      }
    } catch (err) {
      console.error('地图中心点更新失败:', err)
      isUserLocatingRef.current = false
    }
  }, [center, zoom])

  // 初始化地图
  useEffect(() => {
    if (!mapContainerRef.current) return

    const timer = setTimeout(() => {
      if (!mapContainerRef.current) return

      try {
        const map = L.map(mapContainerRef.current, {
          center: [37.0, 102.0],
          zoom: 2,
          zoomControl: false,
          attributionControl: false,
          scrollWheelZoom: true,
          doubleClickZoom: true,
          touchZoom: true,
          dragging: true,
          minZoom: 2,
          maxZoom: 18,
          zoomAnimation: true,
          fadeAnimation: true,
          markerZoomAnimation: true,
          tapTolerance: 15,
          wheelPxPerZoomLevel: 60,
          zoomSnap: 0.5,
          zoomDelta: 0.5
        })

        const tileLayer = L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png', {
          attribution: '',
          opacity: 0.8,
          className: 'map-base-layer'
        })

        tileLayer.addTo(map)

        L.control.zoom({
          position: 'bottomright'
        }).addTo(map)

        // 地图移动结束事件监听
        map.on('moveend', () => {
          const bounds = map.getBounds()
          if (onMapBoundsChange) {
            const geoBounds: GeoBounds = {
              northeast: {
                latitude: bounds.getNorth(),
                longitude: bounds.getEast()
              },
              southwest: {
                latitude: bounds.getSouth(),
                longitude: bounds.getWest()
              }
            }
            onMapBoundsChange(geoBounds)
          }
        })

        mapInstanceRef.current = map

      } catch (err) {
        console.error('地图初始化失败:', err)
        setError('地图初始化失败')
      }
    }, 100)

    return () => {
      clearTimeout(timer)
      if (mapInstanceRef.current) {
        try {
          mapInstanceRef.current.stop()

          markersRef.current.forEach(marker => {
            try {
              mapInstanceRef.current?.removeLayer(marker)
            } catch (err) {
              console.warn('清除标记失败:', err)
            }
          })
          markersRef.current = []

          if (userMarkerRef.current) {
            try {
              mapInstanceRef.current.removeLayer(userMarkerRef.current)
              userMarkerRef.current = null
            } catch (err) {
              console.warn('清除用户标记失败', err)
            }
          }

          mapInstanceRef.current.remove()
          mapInstanceRef.current = null
        } catch (err) {
          console.error('地图清理失败:', err)
          mapInstanceRef.current = null
        }
      }
    }
  }, [])  // 更新项目标记

  useEffect(() => {
    const map = mapInstanceRef.current
    if (!map || loading || !mapContainerRef.current) return

    try {
      if (!map.getContainer()) return
    } catch (err) {
      console.warn('地图容器无效:', err)
      return
    }

    markersRef.current.forEach(marker => {
      try {
        if (map.hasLayer(marker)) {
          map.removeLayer(marker)
        }
      } catch (err) {
        console.warn('移除标记失败:', err)
      }
    })
    markersRef.current = []

    const validProjects = projects.filter(project =>
      project.geolocation?.location?.latitude &&
      project.geolocation?.location?.longitude
    )

    const newMarkers: L.Marker[] = []
    validProjects.forEach(project => {
      try {
        const marker = createProjectMarker(project)
        if (marker && map.getContainer()) {
          marker.addTo(map)
          newMarkers.push(marker)
        }
      } catch (err) {
        console.warn('创建项目标记失败:', err)
      }
    })

    markersRef.current = newMarkers

    if (newMarkers.length > 0 && !center && !isUserCentered && !isUserLocatingRef.current) {
      const allMarkers = [...newMarkers]

      if (userLocation && userMarkerRef.current) {
        allMarkers.push(userMarkerRef.current)
      }

      if (allMarkers.length > 0) {
        const group = L.featureGroup(allMarkers)
        try {
          map.fitBounds(group.getBounds(), {
            padding: [20, 20],
            maxZoom: 14
          })
        } catch (err) {
          console.warn('调整地图视野失败:', err)
        }
      }
    }

  }, [projects, hoveredProjectId, loading, center, isUserCentered])

  // 更新用户位置标记
  useEffect(() => {
    const map = mapInstanceRef.current
    if (!map || loading || !mapContainerRef.current) return

    try {
      if (!map.getContainer()) return
    } catch (err) {
      console.warn('地图容器无效:', err)
      return
    }

    if (userMarkerRef.current) {
      try {
        if (map.hasLayer(userMarkerRef.current)) {
          map.removeLayer(userMarkerRef.current)
        }
        userMarkerRef.current = null
      } catch (err) {
        console.warn('移除用户标记失败:', err)
        userMarkerRef.current = null
      }
    }

    if (userLocation) {
      try {
        const userMarker = createUserMarker(userLocation)
        if (userMarker && map.getContainer()) {
          userMarker.addTo(map)
          userMarkerRef.current = userMarker
        }
      } catch (err) {
        console.warn('创建用户标记失败:', err)
      }
    }
  }, [userLocation, loading])

  // 处理项目卡片操作
  const handleContactFounder = () => {
    if (selectedProject) {
      console.log('联系创始人:', selectedProject.founder_name)
      alert(`即将联系 ${selectedProject.founder_name}`)
    }
  }

  const handleLearnMore = () => {
    if (selectedProject) {
      console.log('了解更多:', selectedProject.title)
      alert(`查看项目详情: ${selectedProject.title}`)
    }
  }

  const handleViewLocation = () => {
    if (selectedProject && mapInstanceRef.current && mapContainerRef.current) {
      try {
        if (mapInstanceRef.current.getContainer()) {
          const { latitude, longitude } = selectedProject.geolocation!.location
          mapInstanceRef.current.setView([latitude, longitude], 16, {
            animate: true,
            duration: 1
          })
        }
      } catch (err) {
        console.warn('项目位置跳转失败:', err)
      }
    }
    setSelectedProject(null)
  }

  const handleCloseCard = () => {
    setSelectedProject(null)
    setPopupPosition(null)
  }

  // 重置到全国视图
  const handleResetToChina = () => {
    if (!mapInstanceRef.current || !mapContainerRef.current) return

    try {
      if (mapInstanceRef.current.getContainer()) {
        mapInstanceRef.current.flyTo([37.0, 102.0], 2, {
          animate: true,
          duration: 2
        })

        if (onResetToDefault) {
          onResetToDefault()
        }
      }
    } catch (err) {
      console.warn('重置地图视图失败:', err)
    }
  }

  return (
    <div className={`relative w-full h-full ${className}`} style={{ ...style, minHeight: '600px' }}>
      {/* 加载状态 */}
      {loading && (
        <div className="absolute inset-0 flex items-center justify-center bg-gray-100 bg-opacity-75 z-10">
          <div className="flex items-center space-x-2">
            <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-500"></div>
            <div className="text-blue-600 font-semibold">
              {externalLoading ? '加载项目数据中...' : '地图初始化中...'}
            </div>
          </div>
        </div>
      )}

      {/* 错误状态 */}
      {error && (
        <div className="absolute inset-0 flex items-center justify-center bg-gray-100 z-10">
          <div className="text-center">
            <div className="text-red-600 font-semibold mb-2">{error}</div>
            <button
              onClick={() => window.location.reload()}
              className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
            >
              重新加载
            </button>
          </div>
        </div>
      )}

      {/* 重置到全国视图按钮 - 只在用户定位后显示 */}
      {!loading && !error && isUserCentered && (
        <div className="absolute top-4 right-4 z-[1000]">
          <button
            onClick={handleResetToChina}
            className="bg-white rounded-lg shadow-md p-2 text-gray-700 hover:bg-gray-50 transition-colors"
            title="查看全国项目"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2H5a2 2 0 00-2-2z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 5a2 2 0 012-2h4a2 2 0 012 2v1H8V5z" />
            </svg>
          </button>
        </div>
      )}
      {/* 项目信息悬浮弹窗 */}
      {!loading && !error && selectedProject && popupPosition && (
        <>
          {/* 背景遮罩 */}
          <div
            className="absolute inset-0 bg-black bg-opacity-10 z-[9999] transition-opacity duration-200"
            onClick={handleCloseCard}
          />

          {/* 悬浮弹窗 - 紧凑版 */}
          <div
            className={`project-popup absolute bg-white shadow-2xl border border-gray-200 z-[10000] overflow-hidden ${popupPosition.placement === 'bottom'
                ? 'fixed bottom-0 left-0 right-0 rounded-t-xl'
                : 'rounded-xl'
              }`}
            style={popupPosition.placement === 'bottom' ? {} : {
              left: `${popupPosition.x}px`,
              top: `${popupPosition.y}px`,
              width: '280px',
              transform: 'translateY(-50%)'
            }}
          >
            {/* 弹窗头部 - 紧凑版 */}
            <div className="relative bg-gradient-to-r from-blue-500 to-blue-600 p-3">
              {/* 箭头指示器 - 仅在桌面端显示 */}
              {popupPosition.placement === 'right' && (
                <div className="absolute left-0 top-1/2 transform -translate-x-2 -translate-y-1/2 hidden md:block">
                  <div className="w-0 h-0 border-t-6 border-b-6 border-r-6 border-transparent border-r-blue-500"></div>
                </div>
              )}
              {popupPosition.placement === 'left' && (
                <div className="absolute right-0 top-1/2 transform translate-x-2 -translate-y-1/2 hidden md:block">
                  <div className="w-0 h-0 border-t-6 border-b-6 border-l-6 border-transparent border-l-blue-500"></div>
                </div>
              )}

              {/* 移动端拖拽指示器 */}
              {popupPosition.placement === 'bottom' && (
                <div className="absolute top-1.5 left-1/2 transform -translate-x-1/2 md:hidden">
                  <div className="w-6 h-0.5 bg-white bg-opacity-40 rounded-full"></div>
                </div>
              )}

              <div className="flex items-center justify-between text-white">
                <div className="flex items-center space-x-2.5 flex-1 min-w-0">
                  <div className="w-8 h-8 rounded-full flex items-center justify-center text-base bg-white bg-opacity-20 flex-shrink-0">
                    {getProjectIcon(selectedProject.type)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="font-bold text-base truncate leading-tight">
                      {selectedProject.title}
                    </h3>
                    <div className="flex items-center space-x-1.5 mt-0.5">
                      <span className="inline-flex items-center px-1.5 py-0.5 rounded text-xs font-medium bg-white bg-opacity-20 capitalize">
                        {selectedProject.type}
                      </span>
                      <span className="inline-flex items-center px-1.5 py-0.5 rounded text-xs font-medium bg-white bg-opacity-20 capitalize">
                        {selectedProject.stage}
                      </span>
                    </div>
                  </div>
                </div>
                <button
                  onClick={handleCloseCard}
                  className="ml-1.5 p-1 text-white hover:bg-white hover:bg-opacity-20 rounded-full transition-colors flex-shrink-0"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            </div>

            {/* 弹窗内容 - 紧凑版，无需滚动 */}
            <div className="p-3">
              {/* 创始人和位置信息 - 合并到一行 */}
              <div className="flex items-center justify-between mb-3 text-sm">
                <div className="flex items-center space-x-2">
                  <div className="w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center">
                    <svg className="w-3 h-3 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                    </svg>
                  </div>
                  <span className="font-medium text-gray-900">
                    {selectedProject.founder_name || '匿名创始人'}
                  </span>
                </div>
                <div className="flex items-center space-x-1 text-gray-600">
                  <svg className="w-3 h-3 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                  </svg>
                  <span className="text-xs">
                    {selectedProject.city || selectedProject.location || '位置未知'}
                    {selectedProject.distance && ` • ${selectedProject.distance.toFixed(1)}km`}
                  </span>
                </div>
              </div>

              {/* 项目描述 - 紧凑显示 */}
              <div className="mb-3">
                <p className="text-gray-600 text-xs leading-relaxed line-clamp-2">
                  {selectedProject.description || '暂无项目描述'}
                </p>
              </div>

              {/* 标签和合作需求 - 水平布局 */}
              <div className="space-y-2 mb-3">
                {/* 项目标签 */}
                {selectedProject.tags && selectedProject.tags.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {selectedProject.tags.slice(0, 3).map((tag, index) => (
                      <span
                        key={index}
                        className="px-1.5 py-0.5 bg-blue-50 text-blue-700 text-xs rounded border border-blue-200"
                      >
                        {tag}
                      </span>
                    ))}
                    {selectedProject.tags.length > 3 && (
                      <span className="px-1.5 py-0.5 bg-gray-100 text-gray-600 text-xs rounded">
                        +{selectedProject.tags.length - 3}
                      </span>
                    )}
                  </div>
                )}

                {/* 寻找合作 */}
                {selectedProject.seeking_roles && selectedProject.seeking_roles.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {selectedProject.seeking_roles.slice(0, 2).map((role, index) => (
                      <span
                        key={index}
                        className="inline-flex items-center px-1.5 py-0.5 bg-green-50 text-green-700 text-xs rounded border border-green-200"
                      >
                        <svg className="w-2.5 h-2.5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" />
                        </svg>
                        {role}
                      </span>
                    ))}
                    {selectedProject.seeking_roles.length > 2 && (
                      <span className="px-1.5 py-0.5 bg-gray-100 text-gray-600 text-xs rounded">
                        +{selectedProject.seeking_roles.length - 2}
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>

            {/* 底部操作按钮 - 紧凑版 */}
            <div className="border-t border-gray-200 p-2 bg-gray-50">
              <div className="grid grid-cols-3 gap-1.5">
                <button
                  onClick={handleContactFounder}
                  className="bg-gradient-to-r from-blue-600 to-blue-700 text-white py-2 px-2 rounded-md font-medium hover:from-blue-700 hover:to-blue-800 transition-all duration-200 flex items-center justify-center text-xs"
                >
                  <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                  联系
                </button>
                <button
                  onClick={handleLearnMore}
                  className="bg-white text-gray-700 py-2 px-2 rounded-md font-medium border border-gray-300 hover:bg-gray-50 transition-colors flex items-center justify-center text-xs"
                >
                  <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  详情
                </button>
                <button
                  onClick={handleViewLocation}
                  className="bg-white text-gray-700 py-2 px-2 rounded-md font-medium border border-gray-300 hover:bg-gray-50 transition-colors flex items-center justify-center text-xs"
                >
                  <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                  </svg>
                  位置
                </button>
              </div>
            </div>
          </div>
        </>
      )}      {
/* 地图统计信息 - 只在没有选中项目时显示 */}
      {!loading && !error && !selectedProject && (
        <div className="absolute bottom-4 left-4 z-[1000] bg-white rounded-lg shadow-md p-3 w-72">
          <div className="text-sm text-gray-600">
            <div className="flex items-center font-medium text-gray-800 mb-2">
              <svg className="w-4 h-4 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-1.447-.894L15 4m0 13V4m-6 3l6-3" />
              </svg>
              {isUserCentered ? '我的周边' : '创业地图'}
            </div>
            <div className="space-y-1">
              <div className="flex items-center">
                <svg className="w-3 h-3 mr-1.5 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                </svg>
                {isUserCentered ? `周边 ${projects.length} 个项目` : `全国 ${projects.length} 个项目`}
              </div>

              {!isUserCentered && (
                <div className="text-xs text-gray-500 mt-2 p-2 bg-blue-50 rounded border border-blue-200">
                  <div className="flex items-center">
                    <svg className="w-3 h-3 mr-1 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    点击右上角定位按钮，查看你周边的项目
                  </div>
                </div>
              )}

              <div className="flex space-x-2 mt-3">
                <button
                  onClick={() => {
                    navigate('/projects/create')
                  }}
                  className="flex-1 bg-blue-600 text-white py-2 px-3 rounded-lg text-xs font-medium hover:bg-blue-700 transition-colors flex items-center justify-center"
                >
                  <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                  </svg>
                  发布项目
                </button>
                <button
                  onClick={() => {
                    if (navigator.share) {
                      navigator.share({
                        title: '创业星球 - 发现身边的创业项目',
                        text: '在创业星球发现优质创业项目，寻找合作伙伴！',
                        url: window.location.href
                      })
                    } else {
                      navigator.clipboard.writeText(window.location.href)
                      alert('链接已复制到剪贴板！')
                    }
                  }}
                  className="flex-1 bg-white text-blue-600 py-2 px-3 rounded-lg text-xs font-medium border border-blue-200 hover:bg-blue-50 transition-colors flex items-center justify-center"
                >
                  <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.367 2.684 3 3 0 00-5.367-2.684z" />
                  </svg>
                  分享
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 地图容器 */}
      <div ref={mapContainerRef} className="w-full h-full" />

      {/* 地图样式 */}
      <style dangerouslySetInnerHTML={{
        __html: `
          .leaflet-container {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
          }
          
          .map-base-layer {
            filter: saturate(0.7) brightness(1.05) contrast(0.95);
            transition: filter 0.3s ease;
          }
          
          .leaflet-tile-pane {
            filter: grayscale(10%) brightness(1.02);
          }
          
          .leaflet-container .leaflet-control-attribution {
            display: none;
          }
          
          .custom-marker {
            background: transparent !important;
            border: none !important;
            filter: saturate(1.2) brightness(1.0) drop-shadow(0 2px 8px rgba(0,0,0,0.3));
            transition: all 0.2s ease;
            z-index: 1000 !important;
          }
          
          .custom-marker:hover {
            filter: saturate(1.3) brightness(1.1) drop-shadow(0 4px 12px rgba(0,0,0,0.4));
            transform: scale(1.05);
          }
          
          .user-marker {
            background: transparent !important;
            border: none !important;
            filter: drop-shadow(0 2px 6px rgba(239,68,68,0.4));
            z-index: 999 !important;
          }
          
          .custom-tooltip {
            background: rgba(0, 0, 0, 0.85) !important;
            color: white !important;
            border: none !important;
            border-radius: 8px !important;
            font-size: 12px !important;
            font-weight: 500 !important;
            padding: 6px 10px !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3) !important;
          }
          
          .custom-tooltip::before {
            border-top-color: rgba(0, 0, 0, 0.85) !important;
          }
          
          .leaflet-control-zoom {
            border: none !important;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15) !important;
          }
          
          .leaflet-control-zoom a {
            background: white !important;
            color: #374151 !important;
            border: none !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
          }
          
          .leaflet-control-zoom a:hover {
            background: #f3f4f6 !important;
            color: #1f2937 !important;
          }
          
          /* 悬浮弹窗动画 */
          .project-popup {
            animation: popupFadeIn 0.2s ease-out forwards;
          }
          
          @keyframes popupFadeIn {
            from {
              opacity: 0;
              transform: translateY(-50%) scale(0.95);
            }
            to {
              opacity: 1;
              transform: translateY(-50%) scale(1);
            }
          }
          
          /* 移动端底部弹出动画 */
          @media (max-width: 768px) {
            .project-popup {
              animation: slideUpFromBottom 0.3s ease-out forwards !important;
            }
            
            @keyframes slideUpFromBottom {
              from {
                transform: translateY(100%);
              }
              to {
                transform: translateY(0);
              }
            }
          }
          
          /* 文本截断 */
          .line-clamp-2 {
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
          }
          
          @media (max-width: 768px) {
            .custom-marker {
              transform: scale(0.9);
            }
          }
        `
      }} />
    </div>
  )
}

export default LeafletMapComponent