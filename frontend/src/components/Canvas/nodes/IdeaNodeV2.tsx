import React, { useState, useCallback } from 'react';
import { Handle, Position, NodeProps, NodeResizer } from '@xyflow/react';
import { Lightbulb, Edit2, Check, X } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export interface IdeaNodeData {
  title: string;
  description?: string;
  usedActions?: string[]; // 已使用的功能
  onEvaluate?: () => void;
  onResearch?: () => void;
  onCompetitor?: () => void;
  onTrends?: () => void;
}

interface ActionButton {
  id: string;
  label: string;
  color: string;
  position: 'top' | 'right' | 'bottom' | 'left';
  onClick: () => void;
}

const IdeaNodeV2 = ({ data, id, selected }: NodeProps) => {
  const nodeData = data as unknown as IdeaNodeData;
  
  const [isEditing, setIsEditing] = useState(false);
  const [title, setTitle] = useState(nodeData.title || '');
  const [description, setDescription] = useState(nodeData.description || '');
  const [showActions, setShowActions] = useState(false);

  const handleSave = () => {
    setIsEditing(false);
    // TODO: 更新到 store
  };

  const handleCancel = () => {
    setTitle(nodeData.title || '');
    setDescription(nodeData.description || '');
    setIsEditing(false);
  };

  // 点击节点显示功能按钮
  const handleNodeClick = useCallback((e: React.MouseEvent) => {
    if (isEditing) return; // 编辑时不显示
    e.stopPropagation();
    setShowActions(!showActions);
    console.log('🎯 节点被点击，显示功能按钮:', !showActions);
  }, [isEditing, showActions]);

  // 功能按钮配置（圆角矩形+仅文字方案）
  const actionButtons: ActionButton[] = [
    {
      id: 'evaluate',
      label: 'AI评估',
      color: 'bg-blue-500 hover:bg-blue-600',
      position: 'top',
      onClick: () => {
        console.log('执行AI评估');
        nodeData.onEvaluate?.();
        setShowActions(false);
      },
    },
    {
      id: 'research',
      label: '用户调研',
      color: 'bg-purple-500 hover:bg-purple-600',
      position: 'right',
      onClick: () => {
        console.log('执行用户调研');
        nodeData.onResearch?.();
        setShowActions(false);
      },
    },
    {
      id: 'competitor',
      label: '竞品分析',
      color: 'bg-orange-500 hover:bg-orange-600',
      position: 'bottom',
      onClick: () => {
        console.log('执行竞品分析');
        nodeData.onCompetitor?.();
        setShowActions(false);
      },
    },
    {
      id: 'trends',
      label: '趋势分析',
      color: 'bg-emerald-500 hover:bg-emerald-600',
      position: 'left',
      onClick: () => {
        console.log('执行趋势分析');
        nodeData.onTrends?.();
        setShowActions(false);
      },
    },
  ];

  // 计算按钮位置（圆角矩形版本，正对节点四周）
  const getButtonPosition = (position: 'top' | 'right' | 'bottom' | 'left') => {
    const gap = 40; // 按钮与节点边缘的间隙
    const buttonHeight = 44; // 按钮高度
    const buttonWidth = 110; // 按钮基础宽度（实际会自适应内容）
    
    switch (position) {
      case 'top':
        return { 
          top: `${-(gap + buttonHeight)}px`, 
          left: `calc(50% - ${buttonWidth / 2}px)`,
        };
      case 'right':
        return { 
          top: `calc(50% - ${buttonHeight / 2}px)`,
          right: `${-(gap + buttonWidth + 10)}px`, 
        };
      case 'bottom':
        return { 
          bottom: `${-(gap + buttonHeight)}px`, 
          left: `calc(50% - ${buttonWidth / 2}px)`,
        };
      case 'left':
        return { 
          top: `calc(50% - ${buttonHeight / 2}px)`,
          left: `${-(gap + buttonWidth + 10)}px`, 
        };
    }
  };


  return (
    <>
      {/* React Flow 内置的调整大小组件 */}
      <NodeResizer
        minWidth={280}
        minHeight={200}
        isVisible={selected}
        lineClassName="border-transparent"
        handleClassName="h-4 w-4 bg-blue-500 rounded-sm border-2 border-white opacity-0 hover:opacity-100 transition-opacity"
        handleStyle={{
          width: '20px',
          height: '20px',
        }}
      />
      
      <div 
        className={`
          bg-white rounded-xl shadow-2xl border-2 border-blue-500 
          transition-all duration-150 w-full h-full
          ${!isEditing ? 'cursor-pointer hover:shadow-3xl' : ''}
        `}
        onClick={handleNodeClick}
      >
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-500 to-indigo-600 text-white p-4 rounded-t-xl">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <Lightbulb className="w-6 h-6" />
              <h3 className="text-lg font-bold">创业想法</h3>
            </div>
            <button
              onClick={(e) => {
                e.stopPropagation();
                setIsEditing(!isEditing);
                setShowActions(false);
              }}
              className="p-1 hover:bg-white/20 rounded transition-colors"
            >
              <Edit2 className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="p-4">
          {isEditing ? (
            <div className="space-y-3">
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="输入创意标题"
                autoFocus
                onClick={(e) => e.stopPropagation()}
              />
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                rows={3}
                placeholder="描述你的创意..."
                onClick={(e) => e.stopPropagation()}
              />
              <div className="flex gap-2">
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleSave();
                  }}
                  className="flex-1 flex items-center justify-center gap-1 px-3 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
                >
                  <Check className="w-4 h-4" />
                  保存
                </button>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleCancel();
                  }}
                  className="flex-1 flex items-center justify-center gap-1 px-3 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors"
                >
                  <X className="w-4 h-4" />
                  取消
                </button>
              </div>
            </div>
          ) : (
            <div>
              <h4 className="text-xl font-bold text-gray-800 mb-2">{title}</h4>
              {description && (
                <p className="text-gray-600 text-sm mb-3">{description}</p>
              )}
              
              {/* 快捷按钮区域 - 预留空间，避免高度变化 */}
              <div className="mt-4 pt-4 border-t border-gray-200 min-h-[60px]">
                {/* 这里可以显示已使用的快捷按钮 */}
                {nodeData.usedActions && nodeData.usedActions.length > 0 && (
                  <div className="flex flex-wrap gap-2">
                    {nodeData.usedActions.map((actionId) => {
                      const actionConfig: Record<string, { label: string; color: string }> = {
                        evaluate: { label: 'AI评估', color: 'bg-blue-50 text-blue-700 border-blue-200 hover:bg-blue-100' },
                        research: { label: '用户调研', color: 'bg-purple-50 text-purple-700 border-purple-200 hover:bg-purple-100' },
                        competitor: { label: '竞品分析', color: 'bg-orange-50 text-orange-700 border-orange-200 hover:bg-orange-100' },
                        trends: { label: '趋势分析', color: 'bg-emerald-50 text-emerald-700 border-emerald-200 hover:bg-emerald-100' },
                      };
                      
                      const config = actionConfig[actionId];
                      if (!config) return null;
                      
                      return (
                        <button
                          key={actionId}
                          onClick={(e) => {
                            e.stopPropagation();
                            // 可以再次执行
                            const callbacks: Record<string, (() => void) | undefined> = {
                              evaluate: nodeData.onEvaluate,
                              research: nodeData.onResearch,
                              competitor: nodeData.onCompetitor,
                              trends: nodeData.onTrends,
                            };
                            callbacks[actionId]?.();
                          }}
                          className={`px-3 py-1.5 rounded-lg transition-colors text-xs font-medium border ${config.color}`}
                        >
                          {config.label}
                        </button>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Handles for connections - 增大判定范围 */}
        <Handle
          type="source"
          position={Position.Top}
          id="top"
          className="w-4 h-4 bg-blue-500 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
          style={{ width: '16px', height: '16px' }}
        />
        <Handle
          type="source"
          position={Position.Right}
          id="right"
          className="w-4 h-4 bg-blue-500 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
          style={{ width: '16px', height: '16px' }}
        />
        <Handle
          type="source"
          position={Position.Bottom}
          id="bottom"
          className="w-4 h-4 bg-blue-500 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
          style={{ width: '16px', height: '16px' }}
        />
        <Handle
          type="source"
          position={Position.Left}
          id="left"
          className="w-4 h-4 bg-blue-500 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
          style={{ width: '16px', height: '16px' }}
        />
      </div>

      {/* 功能按钮 - 圆角矩形+仅文字方案，绝对定位在节点四周 */}
      <AnimatePresence>
        {showActions && !isEditing && actionButtons.map((button) => (
          <motion.button
            key={button.id}
            className={`
              absolute
              flex items-center justify-center
              px-4 py-2.5
              min-w-[100px] max-w-[180px]
              h-[44px]
              rounded-xl
              ${button.color}
              text-white
              shadow-lg hover:shadow-2xl
              border-2 border-white/30
              backdrop-blur-sm
              transition-all duration-200
              cursor-pointer
            `}
            style={getButtonPosition(button.position)}
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            transition={{
              duration: 0.15,
              ease: [0.34, 1.56, 0.64, 1],
            }}
            onClick={(e) => {
              e.stopPropagation();
              button.onClick();
            }}
            whileHover={{ 
              scale: 1.05,
              y: button.position === 'top' ? -2 : 
                 button.position === 'bottom' ? 2 : 0,
              x: button.position === 'left' ? -2 :
                 button.position === 'right' ? 2 : 0,
            }}
            whileTap={{ scale: 0.95 }}
          >
            {/* 背景渐变效果 */}
            <div className="absolute inset-0 bg-gradient-to-br from-white/20 to-transparent rounded-xl" />
            
            {/* 文字内容 */}
            <span className="relative z-10 text-sm font-bold tracking-wide">
              {button.label}
            </span>
            
            {/* Hover 光晕效果 */}
            <motion.div
              className="absolute inset-0 bg-white rounded-xl"
              initial={{ opacity: 0 }}
              whileHover={{ opacity: 0.15 }}
              transition={{ duration: 0.2 }}
            />
          </motion.button>
        ))}
      </AnimatePresence>

      {/* 点击遮罩 - 点击外部关闭菜单 */}
      {showActions && (
        <div
          className="fixed inset-0 z-0"
          onClick={(e) => {
            e.stopPropagation();
            setShowActions(false);
          }}
          style={{ pointerEvents: 'auto' }}
        />
      )}
    </>
  );
};

export default IdeaNodeV2;

