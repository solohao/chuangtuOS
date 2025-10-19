/**
 * 快速RAG连接测试
 */

// 快速测试RAG服务连接
export async function quickRAGTest() {
  const baseUrl = import.meta.env.VITE_RAG_SERVICE_URL || 'http://localhost:1603';
  
  console.log('🔍 快速测试RAG服务连接...');
  console.log(`📍 服务地址: ${baseUrl}`);
  
  try {
    // 1. 测试健康检查
    console.log('1️⃣ 测试健康检查...');
    const healthResponse = await fetch(`${baseUrl}/health`);
    console.log(`健康检查状态: ${healthResponse.status}`);
    
    if (healthResponse.ok) {
      const healthData = await healthResponse.json();
      console.log('✅ 健康检查成功:', healthData);
    } else {
      console.log('❌ 健康检查失败');
      return false;
    }
    
    // 2. 测试根路径
    console.log('2️⃣ 测试根路径...');
    const rootResponse = await fetch(`${baseUrl}/`);
    console.log(`根路径状态: ${rootResponse.status}`);
    
    if (rootResponse.ok) {
      const rootData = await rootResponse.json();
      console.log('✅ 根路径访问成功:', rootData);
    }
    
    // 3. 测试API状态
    console.log('3️⃣ 测试API状态...');
    const statusResponse = await fetch(`${baseUrl}/api/v1/status`);
    console.log(`API状态码: ${statusResponse.status}`);
    
    if (statusResponse.ok) {
      const statusData = await statusResponse.json();
      console.log('✅ API状态获取成功:', statusData);
    } else {
      console.log('❌ API状态获取失败');
    }
    
    // 4. 测试搜索接口
    console.log('4️⃣ 测试搜索接口...');
    const searchResponse = await fetch(`${baseUrl}/api/v1/search`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query: '测试查询',
        top_k: 3
      })
    });
    
    console.log(`搜索接口状态: ${searchResponse.status}`);
    
    if (searchResponse.ok) {
      const searchData = await searchResponse.json();
      console.log('✅ 搜索接口测试成功:', searchData);
    } else {
      const errorText = await searchResponse.text();
      console.log('⚠️ 搜索接口响应:', errorText);
    }
    
    // 5. 测试流式答案生成
    console.log('5️⃣ 测试流式答案生成...');
    try {
      const streamResponse = await fetch(`${baseUrl}/api/v1/generate/answer-stream?query=测试问题&top_k=3`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream',
        },
      });
      
      console.log(`流式接口状态: ${streamResponse.status}`);
      
      if (streamResponse.ok && streamResponse.body) {
        console.log('✅ 流式接口连接成功，开始接收数据...');
        
        const reader = streamResponse.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        let chunkCount = 0;
        
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          
          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6).trim();
              if (data === '[DONE]') {
                console.log('✅ 流式数据接收完成');
                break;
              }
              if (data) {
                chunkCount++;
                try {
                  const chunk = JSON.parse(data);
                  console.log(`📦 接收到数据块 ${chunkCount}:`, chunk.type, chunk.content?.slice(0, 50) + '...');
                } catch (e) {
                  console.log(`📦 接收到原始数据块 ${chunkCount}:`, data.slice(0, 100) + '...');
                }
              }
            }
          }
          
          // 限制测试时间，避免无限等待
          if (chunkCount > 10) {
            console.log('⏰ 测试数据量足够，停止接收');
            break;
          }
        }
        
        console.log(`✅ 流式接口测试完成，共接收 ${chunkCount} 个数据块`);
      } else {
        const errorText = await streamResponse.text();
        console.log('❌ 流式接口测试失败:', errorText);
      }
    } catch (streamError) {
      console.log('❌ 流式接口测试异常:', streamError);
    }
    
    console.log('🎉 RAG服务连接测试完成');
    return true;
    
  } catch (error) {
    console.error('❌ RAG服务连接测试失败:', error);
    console.log('💡 请检查:');
    console.log('   1. RAG服务是否启动: python backend/rag-service/main.py');
    console.log('   2. 端口是否正确: 1603');
    console.log('   3. CORS是否配置正确');
    return false;
  }
}

// 在浏览器控制台中可以直接调用
(window as any).quickRAGTest = quickRAGTest;

export default quickRAGTest;