import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Upload, Plus, X, MapPin, Users, DollarSign, Target, ChevronDown, ChevronUp } from 'lucide-react';
import { ProjectType, ProjectStage, FundingStage, ProjectStatus, ProjectCategory } from '../../types/project.types';
import { ProjectService, CreateProjectData } from '../../services/project.service';
import { supabase } from '../../config/supabase.config';

interface SimplifiedProjectFormData {
  title: string;
  description: string;
  type: ProjectType;
  stage: ProjectStage;
  city: string;
  detailed_address: string;
  work_mode: 'onsite' | 'remote' | 'hybrid';
  team_size_range: '1-3' | '4-10' | '10+';
  seeking_roles: string[];
  funding_stage: FundingStage;
  contact_email: string;
  contact_phone: string;
  
  // 可选展示内容
  tags: string[];
  images: string[];
  demo_url: string;
  website_url: string;
}

const CreateProject: React.FC = () => {
  const navigate = useNavigate();
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  
  const [formData, setFormData] = useState<SimplifiedProjectFormData>({
    title: '',
    description: '',
    type: 'startup',
    stage: 'idea',
    city: '',
    detailed_address: '',
    work_mode: 'hybrid',
    team_size_range: '4-10',
    seeking_roles: [],
    funding_stage: 'pre-seed',
    contact_email: '',
    contact_phone: '',
    tags: [],
    images: [],
    demo_url: '',
    website_url: ''
  });

  const [newRole, setNewRole] = useState('');
  const [newTag, setNewTag] = useState('');
  const [validationErrors, setValidationErrors] = useState<string[]>([]);

  // 保存草稿功能
  const saveDraft = () => {
    const draftData = {
      ...formData,
      timestamp: new Date().toISOString()
    };
    localStorage.setItem('project_draft', JSON.stringify(draftData));
    alert('草稿已保存！');
  };

  // 加载草稿
  const loadDraft = () => {
    const savedDraft = localStorage.getItem('project_draft');
    if (savedDraft) {
      try {
        const draftData = JSON.parse(savedDraft);
        const shouldLoad = window.confirm(
          `发现保存的草稿（${new Date(draftData.timestamp).toLocaleString()}）\n是否加载草稿内容？`
        );
        if (shouldLoad) {
          const { timestamp, ...formDataOnly } = draftData;
          setFormData(formDataOnly);
        }
      } catch (error) {
        console.error('加载草稿失败:', error);
      }
    }
  };

  // 清除草稿
  const clearDraft = () => {
    localStorage.removeItem('project_draft');
  };

  // 组件加载时检查草稿
  useEffect(() => {
    loadDraft();
  }, []);

  // 简化的项目类型（8个主要类型）
  const projectTypes = [
    { value: 'startup', label: '创业项目', description: '商业化创业项目', icon: '🚀' },
    { value: 'tech', label: '技术项目', description: '技术驱动创新', icon: '💻' },
    { value: 'social', label: '社会公益', description: '解决社会问题', icon: '🤝' },
    { value: 'culture', label: '文化创意', description: '文化艺术项目', icon: '🎨' },
    { value: 'education', label: '教育培训', description: '教育创新项目', icon: '📚' },
    { value: 'health', label: '医疗健康', description: '健康医疗项目', icon: '🏥' },
    { value: 'environment', label: '环保绿色', description: '环境保护项目', icon: '🌱' },
    { value: 'other', label: '其他', description: '其他类型项目', icon: '📦' }
  ];

  // 简化的项目阶段（3个）
  const projectStages = [
    { value: 'idea', label: '创意阶段', description: '项目构思和验证' },
    { value: 'mvp', label: '开发阶段', description: '产品开发和测试' },
    { value: 'growth', label: '运营阶段', description: '产品上线和推广' }
  ];

  // 简化的融资阶段（5个主要阶段）
  const fundingStages = [
    { value: 'pre-seed', label: '种子前期', description: '0-50万' },
    { value: 'seed', label: '种子轮', description: '50-200万' },
    { value: 'angel', label: '天使轮', description: '200-500万' },
    { value: 'series-a', label: 'A轮', description: '500-2000万' },
    { value: 'series-b', label: 'B轮及以上', description: '2000万+' }
  ];

  // 预设常见角色
  const commonRoles = [
    '产品经理', '前端开发', '后端开发', '全栈开发', 'UI/UX设计师',
    '市场营销', '商务拓展', '运营专员', '数据分析师', '项目经理'
  ];

  // 热门标签
  const popularTags = [
    'AI人工智能', '区块链', '移动应用', 'SaaS', '电商',
    '社交网络', '金融科技', '教育科技', '医疗科技', '物联网'
  ];

  const handleInputChange = (field: keyof SimplifiedProjectFormData, value: any) => {
    setFormData((prev: any) => ({ ...prev, [field]: value }));
  };

  const addRole = (role: string) => {
    if (role.trim() && !formData.seeking_roles.includes(role.trim()) && formData.seeking_roles.length < 3) {
      handleInputChange('seeking_roles', [...formData.seeking_roles, role.trim()]);
    }
  };

  const removeRole = (index: number) => {
    const newRoles = [...formData.seeking_roles];
    newRoles.splice(index, 1);
    handleInputChange('seeking_roles', newRoles);
  };

  const addTag = (tag: string) => {
    if (tag.trim() && !formData.tags.includes(tag.trim()) && formData.tags.length < 5) {
      handleInputChange('tags', [...formData.tags, tag.trim()]);
    }
  };

  const removeTag = (index: number) => {
    const newTags = [...formData.tags];
    newTags.splice(index, 1);
    handleInputChange('tags', newTags);
  };

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && formData.images.length < 3) {
      const newImages = Array.from(files as FileList).slice(0, 3 - formData.images.length).map((file: File) => URL.createObjectURL(file));
      setFormData((prev: any) => ({ ...prev, images: [...prev.images, ...newImages] }));
    }
  };

  const removeImage = (index: number) => {
    const newImages = [...formData.images];
    newImages.splice(index, 1);
    handleInputChange('images', newImages);
  };

  // 智能默认值转换函数
  const convertToFullProjectData = (): CreateProjectData => {
    // 根据团队规模范围设置具体数值
    const maxTeamSizeMap = {
      '1-3': 3,
      '4-10': 10,
      '10+': 50
    };

    // 根据工作方式设置协作偏好
    const collaborationModeMap = {
      'onsite': 'local_only' as const,
      'remote': 'remote_friendly' as const,
      'hybrid': 'location_flexible' as const
    };

    const locationTypeMap = {
      'onsite': 'physical' as const,
      'remote': 'remote' as const,
      'hybrid': 'hybrid' as const
    };

    // 根据项目类型智能推断分类
    const categoryMap: Record<ProjectType, string> = {
      'startup': 'business',
      'tech': 'technology',
      'social': 'social',
      'culture': 'design',
      'finance': 'finance',
      'education': 'education',
      'health': 'health',
      'environment': 'environment',
      'other': 'other'
    };

    return {
      title: formData.title,
      description: formData.description,
      content: formData.description, // 合并详细内容到描述
      type: formData.type,
      category: categoryMap[formData.type] || 'technology',
      stage: formData.stage,
      location: formData.detailed_address || formData.city,
      city: formData.city,
      province: '', // 可以后续从城市推断
      max_team_size: maxTeamSizeMap[formData.team_size_range],
      seeking_roles: formData.seeking_roles,
      skills: [], // 可以后续补充
      tags: formData.tags,
      funding_stage: formData.funding_stage,
      funding_target: 0, // 可以后续补充
      images: formData.images,
      demo_url: formData.demo_url || undefined,
      website_url: formData.website_url || undefined,
      contact_email: formData.contact_email,
      contact_phone: formData.contact_phone || undefined,
      social_links: {},
      
      // 智能默认的协作偏好设置
      location_type: locationTypeMap[formData.work_mode],
      collaboration_mode: collaborationModeMap[formData.work_mode],
      max_collaboration_distance: formData.work_mode === 'onsite' ? 50 : 500,
      meeting_preference: formData.work_mode === 'remote' ? 'online' : 'both',
      timezone_flexibility: formData.work_mode !== 'onsite',
      collaboration_description: `项目采用${formData.work_mode === 'onsite' ? '现场办公' : formData.work_mode === 'remote' ? '远程办公' : '混合办公'}模式`,
      location_visibility: 'city_only',
      show_exact_address: formData.work_mode === 'onsite' && !!formData.detailed_address,
      allow_contact_for_meetup: true,
      service_area_type: formData.work_mode === 'remote' ? 'global' : 'regional',
      target_regions: formData.city ? [formData.city] : [],
      service_area_description: ''
    };
  };

  const validateForm = (): boolean => {
    const errors: string[] = [];

    if (!formData.title.trim()) {
      errors.push('请输入项目名称');
    }

    if (!formData.description.trim()) {
      errors.push('请输入项目描述');
    }

    if (formData.description.length > 200) {
      errors.push('项目描述不能超过200字');
    }

    if (!formData.city.trim()) {
      errors.push('请选择项目城市');
    }

    if (formData.seeking_roles.length === 0) {
      errors.push('请至少添加一个招募角色');
    }

    if (!formData.contact_email.trim()) {
      errors.push('请输入联系邮箱');
    }

    // 邮箱格式验证
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (formData.contact_email.trim() && !emailRegex.test(formData.contact_email.trim())) {
      errors.push('请输入有效的邮箱地址');
    }

    // 电话号码格式验证（如果填写了）
    if (formData.contact_phone.trim()) {
      const phoneRegex = /^1[3-9]\d{9}$/;
      if (!phoneRegex.test(formData.contact_phone.trim())) {
        errors.push('请输入有效的手机号码');
      }
    }

    setValidationErrors(errors);
    return errors.length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (isSubmitting) return;

    // 表单验证
    if (!validateForm()) {
      return;
    }

    setIsSubmitting(true);

    try {
      const { data: { user }, error: authError } = await supabase.auth.getUser();

      if (authError || !user) {
        alert('请先登录后再创建项目');
        navigate('/login');
        return;
      }

      const projectData = convertToFullProjectData();
      const { project, error } = await ProjectService.createProject(projectData);

      if (error) {
        alert(`项目发布失败: ${error.message || '未知错误'}`);
        return;
      }

      if (project) {
        // 发布成功后清除草稿
        clearDraft();
        
        alert(`🎉 项目"${project.title}"发布成功！`);
        navigate('/projects');
      }
    } catch (error) {
      console.error('项目发布异常:', error);
      alert('项目发布失败，请稍后重试');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 py-8">
        {/* 头部 */}
        <div className="mb-8">
          <button
            onClick={() => navigate('/projects')}
            className="flex items-center text-gray-600 hover:text-gray-800 mb-4"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            返回项目列表
          </button>
          <h1 className="text-3xl font-bold text-gray-900">发布项目</h1>
          <p className="text-gray-600 mt-2">让创意变成现实，3分钟快速发布你的项目</p>
        </div>

        {/* 验证错误提示 */}
        {validationErrors.length > 0 && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <div className="flex items-start">
              <div className="flex-shrink-0">
                <svg className="w-5 h-5 text-red-400" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                </svg>
              </div>
              <div className="ml-3">
                <h3 className="text-sm font-medium text-red-800">请修正以下问题：</h3>
                <ul className="mt-2 text-sm text-red-700 list-disc list-inside">
                  {validationErrors.map((error: string, index: number) => (
                    <li key={index}>{error}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )}

        <form onSubmit={handleSubmit} className="bg-white rounded-lg shadow-sm">
          {/* 第一部分：项目核心信息 */}
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <Target className="w-5 h-5 mr-2 text-blue-500" />
              项目信息
            </h2>

            <div className="space-y-6">
              {/* 项目名称 */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  项目名称 <span className="text-red-500">*</span>
                </label>
                <input
                  type="text"
                  value={formData.title}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleInputChange('title', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="给你的项目起个响亮的名字"
                  required
                />
              </div>

              {/* 项目描述 */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  项目描述 <span className="text-red-500">*</span>
                  <span className="text-gray-500 text-xs ml-2">({formData.description.length}/200)</span>
                </label>
                <textarea
                  value={formData.description}
                  onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => handleInputChange('description', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 min-h-[100px]"
                  placeholder="简要描述你的项目核心价值和目标（200字以内）"
                  maxLength={200}
                  required
                />
              </div>

              {/* 项目类型 */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  项目类型 <span className="text-red-500">*</span>
                </label>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {projectTypes.map((type: any) => (
                    <div
                      key={type.value}
                      onClick={() => handleInputChange('type', type.value)}
                      className={`p-3 border rounded-lg cursor-pointer transition-all hover:shadow-md ${
                        formData.type === type.value
                          ? 'border-blue-500 bg-blue-50 shadow-md'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <div className="text-2xl mb-1">{type.icon}</div>
                      <div className="font-medium text-sm">{type.label}</div>
                      <div className="text-xs text-gray-500 mt-1">{type.description}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* 项目阶段 */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  项目阶段 <span className="text-red-500">*</span>
                </label>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                  {projectStages.map((stage: any) => (
                    <div
                      key={stage.value}
                      onClick={() => handleInputChange('stage', stage.value)}
                      className={`p-4 border rounded-lg cursor-pointer transition-all hover:shadow-md ${
                        formData.stage === stage.value
                          ? 'border-blue-500 bg-blue-50 shadow-md'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <div className="font-medium text-sm">{stage.label}</div>
                      <div className="text-xs text-gray-500 mt-1">{stage.description}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* 第二部分：位置与团队 */}
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <MapPin className="w-5 h-5 mr-2 text-blue-500" />
              位置与团队
            </h2>

            <div className="space-y-6">
              {/* 项目位置 */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    项目城市 <span className="text-red-500">*</span>
                  </label>
                  <input
                    type="text"
                    value={formData.city}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleInputChange('city', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="如：北京、上海、深圳"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    详细地址 <span className="text-gray-500">(可选)</span>
                  </label>
                  <input
                    type="text"
                    value={formData.detailed_address}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleInputChange('detailed_address', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="具体地址或区域"
                  />
                </div>
              </div>

              {/* 工作方式 */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  工作方式 <span className="text-red-500">*</span>
                </label>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                  {[
                    { value: 'onsite', label: '现场办公', description: '团队需要在固定地点工作', icon: '🏢' },
                    { value: 'remote', label: '远程办公', description: '完全远程协作', icon: '🏠' },
                    { value: 'hybrid', label: '混合办公', description: '线上线下结合', icon: '🔄' }
                  ].map((mode: any) => (
                    <div
                      key={mode.value}
                      onClick={() => handleInputChange('work_mode', mode.value)}
                      className={`p-4 border rounded-lg cursor-pointer transition-all hover:shadow-md ${
                        formData.work_mode === mode.value
                          ? 'border-blue-500 bg-blue-50 shadow-md'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <div className="text-xl mb-1">{mode.icon}</div>
                      <div className="font-medium text-sm">{mode.label}</div>
                      <div className="text-xs text-gray-500 mt-1">{mode.description}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* 团队规模和招募角色 */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    团队规模 <span className="text-red-500">*</span>
                  </label>
                  <select
                    value={formData.team_size_range}
                    onChange={(e: React.ChangeEvent<HTMLSelectElement>) => handleInputChange('team_size_range', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="1-3">1-3人（小团队）</option>
                    <option value="4-10">4-10人（中等团队）</option>
                    <option value="10+">10人以上（大团队）</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    招募角色 <span className="text-red-500">*</span> 
                    <span className="text-gray-500 text-xs ml-2">(最多3个)</span>
                  </label>
                  <div className="flex gap-2 mb-2">
                    <input
                      type="text"
                      value={newRole}
                      onChange={(e: React.ChangeEvent<HTMLInputElement>) => setNewRole(e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="输入角色名称"
                      onKeyPress={(e: React.KeyboardEvent<HTMLInputElement>) => {
                        if (e.key === 'Enter') {
                          e.preventDefault();
                          addRole(newRole);
                          setNewRole('');
                        }
                      }}
                    />
                    <button
                      type="button"
                      onClick={() => {
                        addRole(newRole);
                        setNewRole('');
                      }}
                      className="px-3 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition-colors"
                      disabled={formData.seeking_roles.length >= 3}
                    >
                      <Plus className="w-4 h-4" />
                    </button>
                  </div>
                  
                  {/* 常见角色快速选择 */}
                  <div className="mb-3">
                    <div className="text-xs text-gray-500 mb-2">常见角色：</div>
                    <div className="flex flex-wrap gap-1">
                      {commonRoles.slice(0, 6).map((role: string) => (
                        <button
                          key={role}
                          type="button"
                          onClick={() => addRole(role)}
                          className="px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded hover:bg-gray-200 transition-colors"
                          disabled={formData.seeking_roles.includes(role) || formData.seeking_roles.length >= 3}
                        >
                          {role}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* 已选择的角色 */}
                  <div className="flex flex-wrap gap-2">
                    {formData.seeking_roles.map((role: string, index: number) => (
                      <span
                        key={index}
                        className="inline-flex items-center px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
                      >
                        {role}
                        <button
                          type="button"
                          onClick={() => removeRole(index)}
                          className="ml-2 text-blue-600 hover:text-blue-800"
                        >
                          <X className="w-3 h-3" />
                        </button>
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* 第三部分：融资与联系 */}
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <DollarSign className="w-5 h-5 mr-2 text-blue-500" />
              融资与联系
            </h2>

            <div className="space-y-6">
              {/* 融资阶段 */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  融资阶段 <span className="text-red-500">*</span>
                </label>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                  {fundingStages.map((stage: any) => (
                    <div
                      key={stage.value}
                      onClick={() => handleInputChange('funding_stage', stage.value)}
                      className={`p-3 border rounded-lg cursor-pointer transition-all hover:shadow-md ${
                        formData.funding_stage === stage.value
                          ? 'border-blue-500 bg-blue-50 shadow-md'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <div className="font-medium text-sm">{stage.label}</div>
                      <div className="text-xs text-gray-500 mt-1">{stage.description}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* 联系方式 */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    联系邮箱 <span className="text-red-500">*</span>
                  </label>
                  <input
                    type="email"
                    value={formData.contact_email}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleInputChange('contact_email', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="your@email.com"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    联系电话 <span className="text-gray-500">(可选)</span>
                  </label>
                  <input
                    type="tel"
                    value={formData.contact_phone}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleInputChange('contact_phone', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="手机号码"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* 第四部分：展示内容（可折叠） */}
          <div className="p-6">
            <button
              type="button"
              onClick={() => setShowAdvanced(!showAdvanced)}
              className="w-full flex items-center justify-between text-xl font-semibold mb-4 text-left hover:text-blue-600 transition-colors"
            >
              <span className="flex items-center">
                <Upload className="w-5 h-5 mr-2 text-blue-500" />
                🎨 展示内容 <span className="text-gray-500 text-sm ml-2">(可选)</span>
              </span>
              {showAdvanced ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
            </button>

            {showAdvanced && (
              <div className="space-y-6">
                {/* 项目标签 */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    项目标签 <span className="text-gray-500 text-xs ml-2">(最多5个)</span>
                  </label>
                  <div className="flex gap-2 mb-2">
                    <input
                      type="text"
                      value={newTag}
                      onChange={(e: React.ChangeEvent<HTMLInputElement>) => setNewTag(e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="输入标签"
                      onKeyPress={(e: React.KeyboardEvent<HTMLInputElement>) => {
                        if (e.key === 'Enter') {
                          e.preventDefault();
                          addTag(newTag);
                          setNewTag('');
                        }
                      }}
                    />
                    <button
                      type="button"
                      onClick={() => {
                        addTag(newTag);
                        setNewTag('');
                      }}
                      className="px-3 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition-colors"
                      disabled={formData.tags.length >= 5}
                    >
                      <Plus className="w-4 h-4" />
                    </button>
                  </div>
                  
                  {/* 热门标签 */}
                  <div className="mb-3">
                    <div className="text-xs text-gray-500 mb-2">热门标签：</div>
                    <div className="flex flex-wrap gap-1">
                      {popularTags.slice(0, 8).map((tag: string) => (
                        <button
                          key={tag}
                          type="button"
                          onClick={() => addTag(tag)}
                          className="px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded hover:bg-gray-200 transition-colors"
                          disabled={formData.tags.includes(tag) || formData.tags.length >= 5}
                        >
                          {tag}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* 已选择的标签 */}
                  <div className="flex flex-wrap gap-2">
                    {formData.tags.map((tag: string, index: number) => (
                      <span
                        key={index}
                        className="inline-flex items-center px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
                      >
                        {tag}
                        <button
                          type="button"
                          onClick={() => removeTag(index)}
                          className="ml-2 text-blue-600 hover:text-blue-800"
                        >
                          <X className="w-3 h-3" />
                        </button>
                      </span>
                    ))}
                  </div>
                </div>

                {/* 项目图片 */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    项目图片 <span className="text-gray-500 text-xs ml-2">(最多3张)</span>
                  </label>
                  <div className="border-2 border-dashed border-gray-300 rounded-lg p-4">
                    <input
                      type="file"
                      multiple
                      accept="image/*"
                      onChange={handleImageUpload}
                      className="hidden"
                      id="image-upload"
                      disabled={formData.images.length >= 3}
                    />
                    <label
                      htmlFor="image-upload"
                      className={`cursor-pointer flex flex-col items-center justify-center py-4 ${
                        formData.images.length >= 3 ? 'opacity-50 cursor-not-allowed' : ''
                      }`}
                    >
                      <Upload className="w-8 h-8 text-gray-400 mb-2" />
                      <span className="text-sm text-gray-600">点击上传图片</span>
                    </label>
                    
                    {formData.images.length > 0 && (
                      <div className="grid grid-cols-3 gap-2 mt-4">
                        {formData.images.map((image: string, index: number) => (
                          <div key={index} className="relative">
                            <img
                              src={image}
                              alt={`项目图片 ${index + 1}`}
                              className="w-full h-20 object-cover rounded"
                            />
                            <button
                              type="button"
                              onClick={() => removeImage(index)}
                              className="absolute -top-2 -right-2 w-6 h-6 bg-red-500 text-white rounded-full flex items-center justify-center hover:bg-red-600"
                            >
                              <X className="w-3 h-3" />
                            </button>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>

                {/* 演示链接和网站 */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      演示链接
                    </label>
                    <input
                      type="url"
                      value={formData.demo_url}
                      onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleInputChange('demo_url', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="https://demo.example.com"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      项目网站
                    </label>
                    <input
                      type="url"
                      value={formData.website_url}
                      onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleInputChange('website_url', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="https://www.example.com"
                    />
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* 提交按钮 */}
          <div className="px-6 py-4 bg-gray-50 border-t border-gray-200 flex justify-between">
            <button
              type="button"
              onClick={() => navigate('/projects')}
              className="px-6 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50 transition-colors"
            >
              取消
            </button>
            <div className="space-x-3">
              <button
                type="button"
                onClick={saveDraft}
                className="px-6 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50 transition-colors"
                disabled={isSubmitting}
              >
                保存草稿
              </button>
              <button
                type="submit"
                disabled={isSubmitting}
                className="px-6 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isSubmitting ? '发布中...' : '立即发布'}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CreateProject;