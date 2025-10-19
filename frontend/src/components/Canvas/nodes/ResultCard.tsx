import React, { useState } from 'react';
import { Handle, Position, NodeProps, NodeResizer } from '@xyflow/react';
import { CheckCircle, Clock, AlertCircle, ChevronDown, ChevronUp, ExternalLink } from 'lucide-react';

export interface ResultCardData {
  title: string;
  content: string;
  status: 'loading' | 'success' | 'error';
  type: 'evaluation' | 'research' | 'competitor' | 'trends';
  details?: Record<string, any>;
  timestamp?: string;
}

const ResultCard = ({ data, selected }: NodeProps) => {
  const nodeData = data as unknown as ResultCardData;
  const [isExpanded, setIsExpanded] = useState(true);

  const getStatusIcon = () => {
    switch (nodeData.status) {
      case 'loading':
        return <Clock className="w-5 h-5 animate-spin" />;
      case 'success':
        return <CheckCircle className="w-5 h-5" />;
      case 'error':
        return <AlertCircle className="w-5 h-5" />;
    }
  };

  const getStatusColor = () => {
    switch (nodeData.status) {
      case 'loading':
        return 'border-blue-500 bg-blue-50';
      case 'success':
        return 'border-green-500 bg-green-50';
      case 'error':
        return 'border-red-500 bg-red-50';
    }
  };

  const getTypeColor = () => {
    switch (nodeData.type) {
      case 'evaluation':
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
    <>
      {/* React Flow 内置的调整大小组件 */}
      <NodeResizer
        minWidth={280}
        minHeight={150}
        isVisible={selected}
        lineClassName="border-transparent"
        handleClassName="h-4 w-4 bg-blue-500 rounded-sm border-2 border-white opacity-0 hover:opacity-100 transition-opacity"
        handleStyle={{
          width: '20px',
          height: '20px',
        }}
      />
      
      <div className={`bg-white rounded-xl shadow-xl border-2 ${getStatusColor()} w-full h-full`}>
      {/* 所有方向的target handles */}
      <Handle
        type="target"
        position={Position.Top}
        id="top"
        className="w-4 h-4 bg-gray-400 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
        style={{ width: '16px', height: '16px' }}
      />
      <Handle
        type="target"
        position={Position.Right}
        id="right"
        className="w-4 h-4 bg-gray-400 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
        style={{ width: '16px', height: '16px' }}
      />
      <Handle
        type="target"
        position={Position.Bottom}
        id="bottom"
        className="w-4 h-4 bg-gray-400 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
        style={{ width: '16px', height: '16px' }}
      />
      <Handle
        type="target"
        position={Position.Left}
        id="left"
        className="w-4 h-4 bg-gray-400 border-2 border-white hover:w-5 hover:h-5 transition-all cursor-crosshair"
        style={{ width: '16px', height: '16px' }}
      />

      {/* Header */}
      <div className={`bg-gradient-to-r ${getTypeColor()} text-white p-4 rounded-t-xl`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            {getStatusIcon()}
            <h3 className="font-bold text-lg">{nodeData.title}</h3>
          </div>
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="p-1 hover:bg-white/20 rounded transition-colors"
          >
            {isExpanded ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
          </button>
        </div>
        {nodeData.timestamp && (
          <div className="text-xs opacity-80 mt-1">{nodeData.timestamp}</div>
        )}
      </div>

      {/* Content */}
      {isExpanded && (
        <div className="p-4">
          <p className="text-gray-700 text-sm leading-relaxed whitespace-pre-wrap">
            {nodeData.content}
          </p>

          {/* Details - 如果有的话 */}
          {nodeData.details && (
            <div className="mt-4 pt-4 border-t border-gray-200">
              <h4 className="font-semibold text-gray-800 mb-2 text-sm">详细信息</h4>
              <div className="space-y-2">
                {Object.entries(nodeData.details).map(([key, value]) => (
                  <div key={key} className="flex justify-between text-sm">
                    <span className="text-gray-600">{key}:</span>
                    <span className="text-gray-900 font-medium">{String(value)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Action button */}
          <div className="mt-4">
            <button className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors text-sm font-medium">
              <span>查看详情</span>
              <ExternalLink className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
      </div>
    </>
  );
};

export default ResultCard;

