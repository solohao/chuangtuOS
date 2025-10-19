import { supabase } from '../config/supabase.config';

// 数据库连接测试工具
export class DatabaseTest {
    // 测试基本连接
    static async testConnection(): Promise<{
        success: boolean;
        message: string;
        data?: any;
    }> {
        try {
            console.log('🔍 开始测试数据库连接...');

            // 测试简单查询
            const { data, error } = await supabase
                .from('projects')
                .select('id, title, is_published')
                .limit(5);

            if (error) {
                console.error('❌ 数据库查询失败:', error);
                return {
                    success: false,
                    message: `数据库查询失败: ${error.message}`,
                    data: error
                };
            }

            console.log('✅ 数据库连接成功，查询到项目:', data);
            return {
                success: true,
                message: `数据库连接成功，查询到 ${data?.length || 0} 个项目`,
                data
            };

        } catch (error) {
            console.error('❌ 数据库连接异常:', error);
            return {
                success: false,
                message: `数据库连接异常: ${error}`,
                data: error
            };
        }
    }

    // 测试环境变量
    static testEnvironmentVariables(): {
        success: boolean;
        message: string;
        config: any;
    } {
        const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
        const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY;
        const amapKey = import.meta.env.VITE_AMAP_KEY;

        console.log('🔍 检查环境变量...');
        console.log('VITE_SUPABASE_URL:', supabaseUrl ? '✅ 已设置' : '❌ 未设置');
        console.log('VITE_SUPABASE_ANON_KEY:', supabaseAnonKey ? '✅ 已设置' : '❌ 未设置');
        console.log('VITE_AMAP_KEY:', amapKey ? '✅ 已设置' : '❌ 未设置');

        const config = {
            supabaseUrl: supabaseUrl ? `${supabaseUrl.substring(0, 20)}...` : '未设置',
            supabaseAnonKey: supabaseAnonKey ? `${supabaseAnonKey.substring(0, 20)}...` : '未设置',
            amapKey: amapKey ? `${amapKey.substring(0, 10)}...` : '未设置'
        };

        const allSet = !!(supabaseUrl && supabaseAnonKey && amapKey);

        return {
            success: allSet,
            message: allSet ? '所有环境变量已正确设置' : '部分环境变量缺失',
            config
        };
    }

    // 测试认证状态
    static async testAuthStatus(): Promise<{
        success: boolean;
        message: string;
        user?: any;
    }> {
        try {
            console.log('🔍 检查认证状态...');

            const { data: { user }, error } = await supabase.auth.getUser();

            if (error) {
                console.error('❌ 认证检查失败:', error);
                return {
                    success: false,
                    message: `认证检查失败: ${error.message}`
                };
            }

            if (user) {
                console.log('✅ 用户已登录:', user.email);
                return {
                    success: true,
                    message: `用户已登录: ${user.email}`,
                    user: {
                        id: user.id,
                        email: user.email,
                        created_at: user.created_at
                    }
                };
            } else {
                console.log('ℹ️ 用户未登录');
                return {
                    success: true,
                    message: '用户未登录（这是正常状态）'
                };
            }

        } catch (error) {
            console.error('❌ 认证状态检查异常:', error);
            return {
                success: false,
                message: `认证状态检查异常: ${error}`
            };
        }
    }

    // 综合测试
    static async runFullTest(): Promise<void> {
        console.log('🚀 开始数据库连接综合测试...\n');

        // 1. 测试环境变量
        const envTest = this.testEnvironmentVariables();
        console.log('1️⃣ 环境变量测试:', envTest.message);
        console.log('   配置信息:', envTest.config);
        console.log('');

        // 2. 测试认证状态
        const authTest = await this.testAuthStatus();
        console.log('2️⃣ 认证状态测试:', authTest.message);
        if (authTest.user) {
            console.log('   用户信息:', authTest.user);
        }
        console.log('');

        // 3. 测试数据库连接
        const dbTest = await this.testConnection();
        console.log('3️⃣ 数据库连接测试:', dbTest.message);
        if (dbTest.data && Array.isArray(dbTest.data)) {
            console.log('   项目数据:', dbTest.data.map(p => ({ id: p.id, title: p.title })));
        }
        console.log('');

        // 总结
        const allSuccess = envTest.success && authTest.success && dbTest.success;
        console.log('📊 测试总结:');
        console.log(`   环境变量: ${envTest.success ? '✅' : '❌'}`);
        console.log(`   认证状态: ${authTest.success ? '✅' : '❌'}`);
        console.log(`   数据库连接: ${dbTest.success ? '✅' : '❌'}`);
        console.log(`   整体状态: ${allSuccess ? '✅ 全部正常' : '❌ 存在问题'}`);

        return;
    }
}

// 在开发环境下自动运行测试
if (import.meta.env.DEV) {
    // 延迟执行，确保应用初始化完成
    setTimeout(() => {
        DatabaseTest.runFullTest();
    }, 2000);
}