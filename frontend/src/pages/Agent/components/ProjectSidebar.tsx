import React, { useState } from 'react';
import {
  FolderOpen,
  FileText,
  Plus,
  ChevronRight,
  ChevronDown,
  Play,
  Pause,
  Square,
  Eye,
  Users,
  Edit2,
  Trash2,
  MoreVertical
} from 'lucide-react';

interface Project {
  id: string;
  name: string;
  status: 'active' | 'paused' | 'completed';
  type: 'owned' | 'participated' | 'watching';
  progress: number;
  stage: 'idea' | 'validation' | 'growth' | 'expansion';
  health: 'excellent' | 'good' | 'warning' | 'critical';
  teamCompletion: number;
  fundingStatus: number;
  marketValidation: number;
}

interface ProjectSidebarProps {
  collapsed: boolean;
  onToggleCollapse: () => void;
  selectedProject: Project | null;
  onSelectProject: (project: Project | null) => void;
}

const ProjectSidebar: React.FC<ProjectSidebarProps> = ({
  collapsed,
  onToggleCollapse,
  selectedProject,
  onSelectProject
}) => {
  const [expandedSections, setExpandedSections] = useState({
    owned: true,
    participated: true,
    watching: false
  });

  // 将项目数据改为状态管理
  const [projects, setProjects] = useState<Project[]>([
    {
      id: '1',
      name: '我的第一个项目',
      status: 'active',
      type: 'owned',
      progress: 0,
      stage: 'idea',
      health: 'good',
      teamCompletion: 0,
      fundingStatus: 0,
      marketValidation: 0
    }
  ]);

  // 项目重命名状态
  const [editingProjectId, setEditingProjectId] = useState<string | null>(null);
  const [editingName, setEditingName] = useState<string>('');

  // 右键菜单状态
  const [contextMenu, setContextMenu] = useState<{
    show: boolean;
    x: number;
    y: number;
    projectId: string;
  } | null>(null);

  // 新建项目功能
  const handleCreateNewProject = () => {
    const newProject: Project = {
      id: `project_${Date.now()}`,
      name: `新项目 ${projects.filter(p => p.type === 'owned').length + 1}`,
      status: 'active',
      type: 'owned',
      progress: 0,
      stage: 'idea',
      health: 'good',
      teamCompletion: 0,
      fundingStatus: 0,
      marketValidation: 0
    };

    setProjects(prev => [...prev, newProject]);

    // 自动选中新创建的项目
    onSelectProject(newProject);

    // 确保"我的项目"部分是展开的
    setExpandedSections(prev => ({
      ...prev,
      owned: true
    }));
  };

  // 开始重命名项目
  const handleStartRename = (project: Project, e: React.MouseEvent) => {
    e.stopPropagation();
    setEditingProjectId(project.id);
    setEditingName(project.name);
  };

  // 完成重命名
  const handleFinishRename = (projectId: string) => {
    if (editingName.trim()) {
      setProjects(prev => prev.map(p =>
        p.id === projectId
          ? { ...p, name: editingName.trim() }
          : p
      ));

      // 如果重命名的是当前选中的项目，更新选中项目的信息
      if (selectedProject?.id === projectId) {
        const updatedProject = projects.find(p => p.id === projectId);
        if (updatedProject) {
          onSelectProject({ ...updatedProject, name: editingName.trim() });
        }
      }
    }
    setEditingProjectId(null);
    setEditingName('');
  };

  // 取消重命名
  const handleCancelRename = () => {
    setEditingProjectId(null);
    setEditingName('');
  };

  // 删除项目
  const handleDeleteProject = (projectId: string, e?: React.MouseEvent) => {
    e?.stopPropagation();
    if (confirm('确定要删除这个项目吗？此操作不可撤销。')) {
      setProjects(prev => prev.filter(p => p.id !== projectId));

      // 如果删除的是当前选中的项目，清除选中状态
      if (selectedProject?.id === projectId) {
        const remainingProjects = projects.filter(p => p.id !== projectId);
        if (remainingProjects.length > 0) {
          onSelectProject(remainingProjects[0]);
        } else {
          onSelectProject(null);
        }
      }
    }
    setContextMenu(null);
  };

  // 处理右键菜单
  const handleContextMenu = (e: React.MouseEvent, projectId: string) => {
    e.preventDefault();
    e.stopPropagation();
    setContextMenu({
      show: true,
      x: e.clientX,
      y: e.clientY,
      projectId
    });
  };



  // 点击其他地方关闭右键菜单
  React.useEffect(() => {
    const handleClickOutside = () => {
      setContextMenu(null);
    };

    if (contextMenu?.show) {
      document.addEventListener('click', handleClickOutside);
      return () => document.removeEventListener('click', handleClickOutside);
    }
  }, [contextMenu]);

  const getProjectsByType = (type: Project['type']) =>
    projects.filter(p => p.type === type);

  const getStatusIcon = (status: Project['status']) => {
    switch (status) {
      case 'active': return <Play className="w-3 h-3 text-green-500" />;
      case 'paused': return <Pause className="w-3 h-3 text-yellow-500" />;
      case 'completed': return <Square className="w-3 h-3 text-gray-500" />;
    }
  };

  const getTypeIcon = (type: Project['type']) => {
    switch (type) {
      case 'owned': return <FileText className="w-4 h-4" />;
      case 'participated': return <Users className="w-4 h-4" />;
      case 'watching': return <Eye className="w-4 h-4" />;
    }
  };

  const toggleSection = (section: keyof typeof expandedSections) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const renderProjectSection = (
    title: string,
    type: Project['type'],
    sectionKey: keyof typeof expandedSections
  ) => {
    const sectionProjects = getProjectsByType(type);
    const isExpanded = expandedSections[sectionKey];

    return (
      <div className="mb-4">
        <button
          onClick={() => toggleSection(sectionKey)}
          className="w-full flex items-center justify-between p-2 text-xs text-gray-600 uppercase tracking-wide hover:text-gray-800"
        >
          <span>{title} ({sectionProjects.length})</span>
          {isExpanded ?
            <ChevronDown className="w-3 h-3" /> :
            <ChevronRight className="w-3 h-3" />
          }
        </button>

        {isExpanded && (
          <div className="space-y-1">
            {sectionProjects.map(project => (
              <div
                key={project.id}
                onClick={() => onSelectProject(project)}
                onContextMenu={(e) => handleContextMenu(e, project.id)}
                className={`p-2 rounded cursor-pointer text-sm transition-colors relative group ${selectedProject?.id === project.id
                  ? 'bg-blue-100 text-blue-800'
                  : 'hover:bg-gray-100 text-gray-700'
                  }`}
              >
                <div className="flex items-center">
                  {getTypeIcon(type)}
                  <div className="ml-2 flex-1 min-w-0">
                    {editingProjectId === project.id ? (
                      <input
                        type="text"
                        value={editingName}
                        onChange={(e) => setEditingName(e.target.value)}
                        onBlur={() => handleFinishRename(project.id)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter') {
                            handleFinishRename(project.id);
                          } else if (e.key === 'Escape') {
                            handleCancelRename();
                          }
                        }}
                        className="w-full px-1 py-0.5 text-sm border border-blue-300 rounded focus:outline-none focus:border-blue-500"
                        autoFocus
                        onClick={(e) => e.stopPropagation()}
                      />
                    ) : (
                      <span
                        className="truncate block"
                        onDoubleClick={(e) => handleStartRename(project, e)}
                        title="双击重命名"
                      >
                        {project.name}
                      </span>
                    )}
                  </div>
                  <div className="flex items-center gap-1">
                    {getStatusIcon(project.status)}
                    {/* 项目操作按钮 */}
                    <button
                      onClick={(e) => handleContextMenu(e, project.id)}
                      className="opacity-0 group-hover:opacity-100 p-1 hover:bg-gray-200 rounded transition-opacity"
                      title="更多操作"
                    >
                      <MoreVertical className="w-3 h-3" />
                    </button>
                  </div>
                </div>
                <div className="ml-6 mt-1">
                  <div className="flex items-center text-xs">
                    <div className="flex-1 bg-gray-200 rounded-full h-1">
                      <div
                        className="bg-blue-500 h-1 rounded-full transition-all"
                        style={{ width: `${project.progress}%` }}
                      />
                    </div>
                    <span className="ml-2 text-gray-500">{project.progress}%</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className={`bg-white text-gray-900 h-full flex flex-col border-r border-gray-200 ${collapsed ? 'min-w-12' : 'min-w-48'
      }`}>
      {/* 头部 */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          {!collapsed && (
            <h2 className="font-semibold text-gray-800">项目管理器</h2>
          )}
          <button
            onClick={onToggleCollapse}
            className="p-1 hover:bg-gray-100 rounded transition-colors"
            title={collapsed ? "展开侧边栏" : "收起侧边栏"}
          >
            <FolderOpen className="w-4 h-4" />
          </button>
        </div>
      </div>

      {!collapsed && (
        <div className="p-4 flex-1 overflow-y-auto h-0">
          {/* 新建项目按钮 */}
          <div className="mb-6">
            <button
              onClick={handleCreateNewProject}
              className="w-full flex items-center justify-center p-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm font-medium transition-colors"
            >
              <Plus className="w-4 h-4 mr-2" />
              新建项目
            </button>
          </div>

          {/* 项目分类 */}
          {renderProjectSection("我的项目", "owned", "owned")}
          {renderProjectSection("参与项目", "participated", "participated")}
          {renderProjectSection("关注项目", "watching", "watching")}
        </div>
      )}

      {/* 右键菜单 */}
      {contextMenu?.show && (
        <div
          className="fixed bg-white border border-gray-200 rounded-lg shadow-lg py-1 z-50 min-w-32"
          style={{
            left: contextMenu.x,
            top: contextMenu.y,
          }}
          onClick={(e) => e.stopPropagation()}
        >
          <button
            onClick={() => {
              const project = projects.find(p => p.id === contextMenu.projectId);
              if (project) {
                handleStartRename(project, {} as React.MouseEvent);
              }
              setContextMenu(null);
            }}
            className="w-full px-3 py-2 text-left text-sm hover:bg-gray-100 flex items-center gap-2"
          >
            <Edit2 className="w-3 h-3" />
            重命名
          </button>
          <button
            onClick={() => handleDeleteProject(contextMenu.projectId)}
            className="w-full px-3 py-2 text-left text-sm hover:bg-gray-100 text-red-600 flex items-center gap-2"
          >
            <Trash2 className="w-3 h-3" />
            删除
          </button>
        </div>
      )}
    </div>
  );
};

export default ProjectSidebar;