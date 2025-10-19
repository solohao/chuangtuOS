import React, { useState } from 'react';
import { HelpCircle, X, Zap, Eye, Palette, MousePointer } from 'lucide-react';

interface MapGuideProps {
    className?: string;
}

export const MapGuide: React.FC<MapGuideProps> = ({ className = '' }) => {
    const [isOpen, setIsOpen] = useState(false);
    const [currentStep, setCurrentStep] = useState(0);

    const guideSteps = [
        {
            title: '欢迎使用创业地图',
            icon: Zap,
            content: (
                <div className="space-y-3">
                    <p className="text-gray-600">
                        创业星球地图专为展示创业项目而设计，让您轻松发现身边的创业机会。
                    </p>
                    <div className="bg-primary-50 p-3 rounded-lg">
                        <div className="font-medium text-primary-800 mb-2">🚀 核心特色</div>
                        <ul className="text-sm text-primary-700 space-y-1">
                            <li>• 专注项目展示，减少地图干扰</li>
                            <li>• 智能缩放，不同级别显示不同内容</li>
                            <li>• 协作模式可视化，快速识别合作机会</li>
                        </ul>
                    </div>
                </div>
            )
        },
        {
            title: '地图主题选择',
            icon: Palette,
            content: (
                <div className="space-y-3">
                    <p className="text-gray-600">
                        右上角的主题选择器提供了三种专为创业项目优化的地图样式：
                    </p>
                    <div className="space-y-2">
                        <div className="flex items-start space-x-3 p-2 bg-green-50 rounded-lg">
                            <div className="w-2 h-2 bg-green-500 rounded-full mt-2"></div>
                            <div>
                                <div className="font-medium text-green-800">创业专用（推荐）</div>
                                <div className="text-sm text-green-700">隐藏复杂街道信息，突出项目位置</div>
                            </div>
                        </div>
                        <div className="flex items-start space-x-3 p-2 bg-blue-50 rounded-lg">
                            <div className="w-2 h-2 bg-blue-500 rounded-full mt-2"></div>
                            <div>
                                <div className="font-medium text-blue-800">商务风格</div>
                                <div className="text-sm text-blue-700">保留重要地标，适合商务展示</div>
                            </div>
                        </div>
                        <div className="flex items-start space-x-3 p-2 bg-gray-50 rounded-lg">
                            <div className="w-2 h-2 bg-gray-500 rounded-full mt-2"></div>
                            <div>
                                <div className="font-medium text-gray-800">科技深色</div>
                                <div className="text-sm text-gray-700">现代感设计，适合科技项目</div>
                            </div>
                        </div>
                    </div>
                </div>
            )
        },
        {
            title: '智能显示模式',
            icon: Eye,
            content: (
                <div className="space-y-3">
                    <p className="text-gray-600">
                        地图会根据缩放级别和项目密度自动调整显示方式：
                    </p>
                    <div className="space-y-3">
                        <div className="border-l-4 border-blue-500 pl-3">
                            <div className="font-medium text-gray-900">标记模式</div>
                            <div className="text-sm text-gray-600">项目较少时，显示单个项目标记</div>
                        </div>
                        <div className="border-l-4 border-yellow-500 pl-3">
                            <div className="font-medium text-gray-900">聚合模式</div>
                            <div className="text-sm text-gray-600">项目密集时，自动聚合避免重叠</div>
                        </div>
                        <div className="border-l-4 border-red-500 pl-3">
                            <div className="font-medium text-gray-900">热力图模式</div>
                            <div className="text-sm text-gray-600">超远距离时，显示项目密度分布</div>
                        </div>
                    </div>
                </div>
            )
        },
        {
            title: '项目标记说明',
            icon: MousePointer,
            content: (
                <div className="space-y-3">
                    <p className="text-gray-600">
                        每个项目标记包含丰富的信息，帮助您快速了解项目特点：
                    </p>
                    <div className="space-y-3">
                        <div className="flex items-center space-x-3">
                            <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center text-white">
                                🚀
                            </div>
                            <div>
                                <div className="font-medium">项目类型图标</div>
                                <div className="text-sm text-gray-600">不同类型项目使用不同emoji图标</div>
                            </div>
                        </div>
                        <div className="flex items-center space-x-3">
                            <div className="relative">
                                <div className="w-8 h-8 bg-purple-500 rounded-full flex items-center justify-center text-white">
                                    💻
                                </div>
                                <div className="absolute -bottom-1 -right-1 w-4 h-4 bg-white border-2 border-purple-500 rounded-full flex items-center justify-center text-xs">
                                    🔄
                                </div>
                            </div>
                            <div>
                                <div className="font-medium">协作模式徽章</div>
                                <div className="text-sm text-gray-600">右下角显示协作方式（实体/远程/混合）</div>
                            </div>
                        </div>
                        <div className="bg-yellow-50 p-3 rounded-lg">
                            <div className="font-medium text-yellow-800 mb-1">💡 交互提示</div>
                            <div className="text-sm text-yellow-700">
                                悬停查看项目标题，点击查看详细信息
                            </div>
                        </div>
                    </div>
                </div>
            )
        }
    ];

    const currentGuide = guideSteps[currentStep];
    const IconComponent = currentGuide.icon;

    return (
        <>
            {/* 帮助按钮 */}
            <button
                onClick={() => setIsOpen(true)}
                className={`flex items-center space-x-2 px-3 py-2 bg-white rounded-lg shadow-md border hover:shadow-lg transition-shadow ${className}`}
                title="地图使用指南"
            >
                <HelpCircle className="w-4 h-4 text-gray-600" />
                <span className="text-sm text-gray-700">指南</span>
            </button>

            {/* 指南弹窗 */}
            {isOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
                    {/* 遮罩层 */}
                    <div
                        className="absolute inset-0 bg-black bg-opacity-50"
                        onClick={() => setIsOpen(false)}
                    />

                    {/* 指南内容 */}
                    <div className="relative bg-white rounded-xl shadow-2xl max-w-md w-full max-h-[80vh] overflow-hidden">
                        {/* 头部 */}
                        <div className="flex items-center justify-between p-4 border-b">
                            <div className="flex items-center space-x-3">
                                <div className="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center">
                                    <IconComponent className="w-4 h-4 text-primary-600" />
                                </div>
                                <h3 className="font-semibold text-gray-900">{currentGuide.title}</h3>
                            </div>
                            <button
                                onClick={() => setIsOpen(false)}
                                className="p-1 hover:bg-gray-100 rounded-lg transition-colors"
                            >
                                <X className="w-5 h-5 text-gray-500" />
                            </button>
                        </div>

                        {/* 内容 */}
                        <div className="p-4 overflow-y-auto max-h-96">
                            {currentGuide.content}
                        </div>

                        {/* 底部导航 */}
                        <div className="flex items-center justify-between p-4 border-t bg-gray-50">
                            <div className="flex space-x-1">
                                {guideSteps.map((_, index) => (
                                    <button
                                        key={index}
                                        onClick={() => setCurrentStep(index)}
                                        className={`w-2 h-2 rounded-full transition-colors ${index === currentStep ? 'bg-primary-500' : 'bg-gray-300'
                                            }`}
                                    />
                                ))}
                            </div>

                            <div className="flex space-x-2">
                                {currentStep > 0 && (
                                    <button
                                        onClick={() => setCurrentStep(currentStep - 1)}
                                        className="px-3 py-1.5 text-sm text-gray-600 hover:text-gray-800 transition-colors"
                                    >
                                        上一步
                                    </button>
                                )}

                                {currentStep < guideSteps.length - 1 ? (
                                    <button
                                        onClick={() => setCurrentStep(currentStep + 1)}
                                        className="px-4 py-1.5 bg-primary-500 text-white text-sm rounded-lg hover:bg-primary-600 transition-colors"
                                    >
                                        下一步
                                    </button>
                                ) : (
                                    <button
                                        onClick={() => setIsOpen(false)}
                                        className="px-4 py-1.5 bg-green-500 text-white text-sm rounded-lg hover:bg-green-600 transition-colors"
                                    >
                                        开始使用
                                    </button>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </>
    );
};

export default MapGuide;