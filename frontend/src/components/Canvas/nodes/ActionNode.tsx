import React from 'react';
import { Handle, Position, NodeProps } from '@xyflow/react';
import { Sparkles } from 'lucide-react';

export interface ActionNodeData {
  label: string;
  icon: string;
  action: string;
  description?: string;
  onClick?: () => void;
}

const ActionNode = ({ data }: NodeProps) => {
  const nodeData = data as unknown as ActionNodeData;
  const getGradientColor = (action: string) => {
    switch (action) {
      case 'evaluate':
        return 'from-blue-500 to-cyan-500';
      case 'research':
        return 'from-purple-500 to-pink-500';
      case 'competitor':
        return 'from-orange-500 to-red-500';
      case 'trends':
        return 'from-green-500 to-emerald-500';
      default:
        return 'from-gray-500 to-slate-500';
    }
  };

  return (
    <div className="relative group">
      <Handle
        type="target"
        position={Position.Left}
        className="w-4 h-4 bg-gray-400 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
        style={{ width: '16px', height: '16px' }}
      />
      
      <button
        onClick={nodeData.onClick}
        className={`
          bg-gradient-to-br ${getGradientColor(nodeData.action || '')}
          text-white px-4 py-3 rounded-xl shadow-lg
          hover:shadow-2xl hover:scale-105
          active:scale-95
          transition-all duration-200
          min-w-[140px]
          cursor-pointer
        `}
      >
        <div className="flex items-center gap-2">
          <span className="text-2xl">{nodeData.icon}</span>
          <div className="text-left">
            <div className="font-semibold text-sm">{nodeData.label}</div>
            {nodeData.description && (
              <div className="text-xs opacity-80">{nodeData.description}</div>
            )}
          </div>
        </div>
      </button>

      {/* Sparkle effect on hover */}
      <div className="absolute -top-1 -right-1 opacity-0 group-hover:opacity-100 transition-opacity">
        <Sparkles className="w-4 h-4 text-yellow-400 animate-pulse" />
      </div>

      <Handle
        type="source"
        position={Position.Right}
        className="w-4 h-4 bg-gray-400 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
        style={{ width: '16px', height: '16px' }}
      />
    </div>
  );
};

export default ActionNode;

