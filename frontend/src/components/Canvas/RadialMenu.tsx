import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface RadialMenuItem {
  id: string;
  label: string;
  icon: string;
  color: string;
  onClick: () => void;
  disabled?: boolean;
}

interface RadialMenuProps {
  isOpen: boolean;
  items: RadialMenuItem[];
  centerX: number;
  centerY: number;
  radius?: number;
  onClose?: () => void;
}

const RadialMenu: React.FC<RadialMenuProps> = ({
  isOpen,
  items,
  centerX,
  centerY,
  radius = 120,
  onClose
}) => {
  const [positions, setPositions] = useState<{ x: number; y: number }[]>([]);

  // 计算每个按钮的位置（圆形分布）
  useEffect(() => {
    if (items.length === 0) return;

    const angleStep = (2 * Math.PI) / items.length;
    const startAngle = -Math.PI / 2; // 从顶部开始

    const newPositions = items.map((_, index) => {
      const angle = startAngle + angleStep * index;
      return {
        x: centerX + radius * Math.cos(angle),
        y: centerY + radius * Math.sin(angle),
      };
    });

    console.log('🔵 RadialMenu位置计算:', { 
      isOpen, 
      centerX, 
      centerY, 
      radius, 
      itemsCount: items.length,
      positions: newPositions 
    });

    setPositions(newPositions);
  }, [items.length, centerX, centerY, radius, isOpen]);

  // 点击背景关闭菜单
  const handleBackdropClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    onClose?.();
  };

  if (!isOpen) {
    console.log('❌ RadialMenu已关闭');
    return null;
  }

  console.log('✅ RadialMenu正在渲染:', { isOpen, centerX, centerY, itemsCount: items.length });

  return (
    <div
      className="fixed inset-0 z-50"
      style={{ pointerEvents: isOpen ? 'auto' : 'none' }}
      onClick={handleBackdropClick}
    >
      {/* 半透明背景 */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="absolute inset-0 bg-black/10"
      />

      {/* 中心连接线 */}
      <AnimatePresence>
        {isOpen && positions.map((pos, index) => (
          <motion.div
            key={`line-${index}`}
            className="absolute"
            style={{
              left: centerX,
              top: centerY,
              width: 2,
              height: Math.sqrt(Math.pow(pos.x - centerX, 2) + Math.pow(pos.y - centerY, 2)),
              transformOrigin: 'top center',
              transform: `rotate(${Math.atan2(pos.y - centerY, pos.x - centerX) + Math.PI / 2}rad)`,
            }}
            initial={{ scaleY: 0, opacity: 0 }}
            animate={{ scaleY: 1, opacity: 0.2 }}
            exit={{ scaleY: 0, opacity: 0 }}
            transition={{ duration: 0.3, delay: index * 0.05 }}
          >
            <div className="w-full h-full bg-gradient-to-b from-blue-400 to-transparent" />
          </motion.div>
        ))}
      </AnimatePresence>

      {/* 圆形菜单按钮 */}
      <AnimatePresence>
        {isOpen && items.map((item, index) => {
          const pos = positions[index];
          if (!pos) return null;

          return (
            <motion.button
              key={item.id}
              className={`
                absolute flex flex-col items-center justify-center
                w-20 h-20 rounded-full
                shadow-xl border-2 border-white
                ${item.disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer hover:scale-110'}
                transition-all duration-200
                ${item.color}
              `}
              style={{
                left: pos.x - 40, // 减去按钮宽度的一半
                top: pos.y - 40,  // 减去按钮高度的一半
              }}
              initial={{ scale: 0, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0, opacity: 0 }}
              transition={{
                type: 'spring',
                stiffness: 300,
                damping: 20,
                delay: index * 0.05,
              }}
              onClick={(e) => {
                e.stopPropagation();
                if (!item.disabled) {
                  item.onClick();
                  onClose?.();
                }
              }}
              whileHover={{ scale: item.disabled ? 1 : 1.1 }}
              whileTap={{ scale: item.disabled ? 1 : 0.95 }}
              disabled={item.disabled}
            >
              {/* 图标 */}
              <span className="text-2xl mb-1">{item.icon}</span>
              {/* 标签 */}
              <span className="text-xs font-medium text-white">{item.label}</span>
              
              {/* 光晕效果 */}
              <motion.div
                className="absolute inset-0 rounded-full bg-white"
                initial={{ opacity: 0 }}
                animate={{ opacity: [0, 0.3, 0] }}
                transition={{ duration: 2, repeat: Infinity }}
                style={{ filter: 'blur(8px)' }}
              />
            </motion.button>
          );
        })}
      </AnimatePresence>

      {/* 中心提示圆圈 */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            className="absolute w-8 h-8 rounded-full bg-blue-500/30 border-2 border-blue-500"
            style={{
              left: centerX - 16,
              top: centerY - 16,
            }}
            initial={{ scale: 0, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0, opacity: 0 }}
            transition={{ type: 'spring', stiffness: 300, damping: 20 }}
          >
            <motion.div
              className="absolute inset-0 rounded-full bg-blue-500"
              animate={{ scale: [1, 1.5, 1], opacity: [0.5, 0, 0.5] }}
              transition={{ duration: 2, repeat: Infinity }}
            />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default RadialMenu;

