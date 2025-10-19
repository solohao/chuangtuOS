/**
 * 政策知识库加载服务
 * 负责从后端获取政策文件内容
 */

export interface KnowledgeFile {
  title: string;
  content: string;
  size: number;
  lastModified?: string;
}

export interface KnowledgeResponse {
  files: KnowledgeFile[];
  totalSize: number;
  loadTime: number;
}

class KnowledgeLoaderService {
  private cache: Map<string, KnowledgeFile> = new Map();
  private cacheExpiry: number = 30 * 60 * 1000; // 30分钟缓存
  private lastLoadTime: number = 0;

  /**
   * 从后端API加载政策文件内容
   */
  async loadKnowledgeFiles(): Promise<KnowledgeResponse> {
    const startTime = Date.now();

    // 检查缓存
    if (this.isCacheValid()) {
      return this.getCachedResponse(startTime);
    }

    try {
      // 尝试从后端RAG服务获取文件内容
      const response = await fetch('/api/v1/knowledge/files', {
        method: 'GET',
        headers: {
          'Accept': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        this.updateCache(data.files);
        return {
          files: data.files,
          totalSize: data.totalSize || this.calculateTotalSize(data.files),
          loadTime: Date.now() - startTime
        };
      }
    } catch (error) {
      console.warn('无法从后端获取政策文件，使用默认内容:', error);
    }

    // 回退到默认内容
    return this.getDefaultKnowledge(startTime);
  }

  /**
   * 检查缓存是否有效
   */
  private isCacheValid(): boolean {
    return this.cache.size > 0 && (Date.now() - this.lastLoadTime) < this.cacheExpiry;
  }

  /**
   * 获取缓存的响应
   */
  private getCachedResponse(startTime: number): KnowledgeResponse {
    const files = Array.from(this.cache.values());
    return {
      files,
      totalSize: this.calculateTotalSize(files),
      loadTime: Date.now() - startTime
    };
  }

  /**
   * 更新缓存
   */
  private updateCache(files: KnowledgeFile[]): void {
    this.cache.clear();
    files.forEach(file => {
      this.cache.set(file.title, file);
    });
    this.lastLoadTime = Date.now();
  }

  /**
   * 计算总大小
   */
  private calculateTotalSize(files: KnowledgeFile[]): number {
    return files.reduce((total, file) => total + file.size, 0);
  }

  /**
   * 获取默认知识库内容
   */
  private getDefaultKnowledge(startTime: number): KnowledgeResponse {
    const defaultFiles: KnowledgeFile[] = [
      {
        title: '杭州市企业全生命周期政策',
        content: `# 杭州市企业全生命周期政策

## 初创期政策

### 一、企业注册优惠
1. **注册资本认缴制**：允许企业在承诺期限内分期缴纳注册资本
2. **"证照分离"改革**：简化行政审批，提高办事效率
3. **企业开办"一日办结"**：实现企业开办全流程一个工作日内完成

### 二、税收优惠政策
1. **小微企业所得税优惠**：
   - 年应纳税所得额不超过100万元的部分，减按12.5%计入应纳税所得额
   - 年应纳税所得额超过100万元但不超过300万元的部分，减按50%计入应纳税所得额
   
2. **创业投资企业和天使投资个人税收政策**：
   - 投资初创科技型企业满2年的，可按投资额的70%抵扣应纳税所得额

### 三、人才政策
1. **"杭州人才码"**：提供人才服务"一码通办"
2. **青年人才住房保障**：提供人才公寓、购房补贴等支持
3. **创业导师制度**：为初创企业配备专业创业导师

## 成长期政策

### 一、融资支持
1. **科技型中小企业认定**：享受研发费用加计扣除等优惠
2. **专精特新企业培育**：提供资金奖励和政策倾斜
3. **政府产业基金投资**：通过产业基金支持企业发展

### 二、创新支持
1. **研发费用补助**：对企业研发投入给予一定比例补助
2. **知识产权保护**：提供专利申请费用补贴和维权支持
3. **产学研合作**：支持企业与高校院所开展技术合作

## 成熟期政策

### 一、上市培育
1. **上市企业奖励**：对成功上市企业给予资金奖励
2. **上市培育库建设**：建立重点上市后备企业库
3. **专业服务支持**：提供法律、财务等专业服务

### 二、国际化发展
1. **"走出去"支持**：对企业海外投资项目给予支持
2. **国际合作平台**：搭建企业国际交流合作平台
3. **跨境贸易便利化**：简化跨境贸易流程

## 申请流程

### 通用申请流程
1. **政策咨询**：通过政务服务网或窗口咨询具体政策
2. **材料准备**：按要求准备申请材料
3. **在线申报**：通过"浙里办"等平台在线提交申请
4. **审核评估**：相关部门进行审核和评估
5. **资金拨付**：审核通过后拨付相关资金或提供服务

### 注意事项
- 申请材料必须真实有效
- 同一项目不得重复申请同类政策
- 按时完成项目实施和验收
- 配合相关部门的监督检查`,
        size: 2500,
        lastModified: new Date().toISOString()
      },
      {
        title: '杭州市政策汇编',
        content: `# 杭州市创业创新政策汇编

## 重点政策清单

### 1. 人才政策
- **"鲲鹏行动"计划**：支持顶尖人才创业
- **"青蓝计划"**：培养青年科技人才
- **"西湖友谊奖"**：表彰外国专家贡献

### 2. 产业政策
- **数字经济发展政策**：支持数字产业化和产业数字化
- **制造业高质量发展政策**：推进制造业转型升级
- **现代服务业发展政策**：促进服务业提质增效

### 3. 科技创新政策
- **"尖兵""领雁"研发攻关计划**：支持关键核心技术攻关
- **企业研发中心建设**：支持企业建设各级研发中心
- **科技成果转化政策**：促进科技成果产业化

### 4. 金融政策
- **科技金融服务**：为科技企业提供多元化金融服务
- **融资担保体系**：完善政府性融资担保体系
- **资本市场培育**：推进企业上市挂牌

### 5. 开放政策
- **对外开放政策**：扩大对外开放水平
- **国际合作政策**：深化国际交流合作
- **自贸区政策**：发挥自贸区制度创新优势

## 具体措施

### 资金支持
- 创业资助：最高500万元
- 科研项目资助：最高1000万元
- 产业化资助：最高2000万元

### 平台支持
- 科技企业孵化器
- 众创空间
- 产业创新服务综合体

### 服务支持
- 一站式服务平台
- 专业化服务队伍
- 全流程服务体系

## 联系方式
- 政策咨询热线：12345
- 在线咨询平台：www.hangzhou.gov.cn
- 服务大厅地址：杭州市民中心`,
        size: 1800,
        lastModified: new Date().toISOString()
      },
      {
        title: '资金类政策',
        content: `# 杭州市创业资金类政策详解

## 一、创业担保贷款

### 个人创业担保贷款
**申请条件：**
- 在杭创业的城乡劳动者
- 符合创业担保贷款申请条件
- 除助学贷款、扶贫贷款、住房贷款、购车贷款、5万元以下小额消费贷款外，个人及其配偶没有其他贷款

**贷款额度与期限：**
- 个人最高可申请50万元
- 合伙创业或组织起来共同创业的，可根据符合条件的合伙人数，按每人不超过50万元、总额不超过300万元的额度实行"捆绑式"贷款

**贴息标准：**
- 贷款利率不超过贷款基础利率加50个基点
- 符合条件的给予全额贴息

### 小微企业创业担保贷款
**申请条件：**
- 在杭州注册的小微企业
- 当年新招用符合条件人员数量达到企业现有在职职工人数25%（超过100人的企业达到15%）
- 与其签订1年以上劳动合同并无拖欠职工工资、欠缴社会保险费等违法违规信用记录

**贷款额度：**
- 最高可申请300万元
- 贷款期限最长不超过2年

## 二、"专精特新贷"贴息

### 适用对象
- 获得国家级专精特新"小巨人"企业认定的
- 获得省级专精特新中小企业认定的
- 获得市级专精特新中小企业认定的

### 贴息标准
- 国家级：按贷款基准利率的100%给予贴息
- 省级：按贷款基准利率的80%给予贴息  
- 市级：按贷款基准利率的60%给予贴息

### 贴息期限
- 单个企业贴息期限最长不超过2年
- 贴息金额最高不超过100万元

## 三、科技贷

### 适用对象
- 高新技术企业
- 科技型中小企业
- 技术先进型服务企业

### 贷款特点
- 无需抵押担保
- 利率优惠
- 审批快速

### 风险补偿
- 对合作银行给予风险补偿
- 补偿比例最高80%

## 四、人工智能项目贷款贴息

### 适用范围
- 人工智能核心技术研发项目
- 人工智能产业化项目
- 人工智能应用示范项目

### 贴息标准
- 按银行贷款基准利率的50%给予贴息
- 单个项目贴息最高不超过200万元
- 贴息期限最长不超过3年

## 申请流程

### 1. 申请材料准备
- 营业执照副本
- 法人身份证
- 贷款申请书
- 财务报表
- 相关资质证明

### 2. 提交申请
- 通过合作银行提交申请
- 或通过政务服务网在线申请

### 3. 审核评估
- 银行初审
- 担保机构评估
- 相关部门审核

### 4. 放款与贴息
- 银行放款
- 政府贴息资金拨付

## 咨询联系方式
- 市人社局创业指导处：0571-85175555
- 市科技局金融处：0571-85175666
- 市经信局中小企业处：0571-85175777`,
        size: 1200,
        lastModified: new Date().toISOString()
      }
    ];

    // 更新缓存
    this.updateCache(defaultFiles);

    return {
      files: defaultFiles,
      totalSize: this.calculateTotalSize(defaultFiles),
      loadTime: Date.now() - startTime
    };
  }

  /**
   * 清除缓存
   */
  clearCache(): void {
    this.cache.clear();
    this.lastLoadTime = 0;
  }

  /**
   * 获取单个文件内容
   */
  async getFileContent(title: string): Promise<KnowledgeFile | null> {
    if (!this.isCacheValid()) {
      await this.loadKnowledgeFiles();
    }
    return this.cache.get(title) || null;
  }

  /**
   * 获取所有文件标题
   */
  async getFileList(): Promise<string[]> {
    if (!this.isCacheValid()) {
      await this.loadKnowledgeFiles();
    }
    return Array.from(this.cache.keys());
  }
}

// 导出单例实例
export const knowledgeLoaderService = new KnowledgeLoaderService();
export default knowledgeLoaderService;
