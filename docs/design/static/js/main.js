// 基础交互功能
document.addEventListener('DOMContentLoaded', function() {
  // 主题切换功能
  const themeOptions = document.querySelectorAll('.theme-option');
  themeOptions.forEach(option => {
    option.addEventListener('click', function() {
      // 移除其他主题的active状态
      themeOptions.forEach(opt => opt.classList.remove('active'));
      
      // 添加当前主题的active状态
      this.classList.add('active');
      
      // 在实际应用中，这里会应用主题样式
      const theme = this.dataset.theme;
      console.log(`切换到主题: ${theme}`);
    });
  });

  // 布局切换功能
  const layoutOptions = document.querySelectorAll('.layout-option');
  layoutOptions.forEach(option => {
    option.addEventListener('click', function() {
      // 移除其他布局的active状态
      layoutOptions.forEach(opt => opt.classList.remove('active'));
      
      // 添加当前布局的active状态
      this.classList.add('active');
      
      // 在实际应用中，这里会改变幻灯片布局
      const layout = this.dataset.layout;
      console.log(`切换到布局: ${layout}`);
    });
  });

  // 新建幻灯片按钮
  const createNewBtn = document.getElementById('createNewBtn');
  if (createNewBtn) {
    createNewBtn.addEventListener('click', function() {
      window.location.href = 'create.html';
    });
  }

  // 开始创作按钮
  const startBtn = document.getElementById('startBtn');
  if (startBtn) {
    startBtn.addEventListener('click', function() {
      window.location.href = 'dashboard.html';
    });
  }

  // 导出按钮
  const exportBtn = document.getElementById('exportBtn');
  if (exportBtn) {
    exportBtn.addEventListener('click', function() {
      alert('导出功能：选择导出格式 (PPTX/PDF/PNG)');
    });
  }

  // 分享按钮
  const shareBtn = document.getElementById('shareBtn');
  if (shareBtn) {
    shareBtn.addEventListener('click', function() {
      alert('生成分享链接：设置权限和有效期');
    });
  }

  // AI优化按钮
  const aiOptimizeBtn = document.getElementById('aiOptimizeBtn');
  if (aiOptimizeBtn) {
    aiOptimizeBtn.addEventListener('click', function() {
      alert('AI优化：选择优化类型 (精简/扩写/学术化)');
    });
  }

  // 模拟打字机效果
  const simulateTyping = () => {
    const elements = document.querySelectorAll('[contenteditable="true"]');
    elements.forEach(el => {
      const text = el.textContent;
      el.textContent = '';
      let i = 0;
      const typing = setInterval(() => {
        if (i < text.length) {
          el.textContent += text.charAt(i);
          i++;
        } else {
          clearInterval(typing);
        }
      }, 50);
    });
  };

  // 在编辑器页面模拟打字机效果
  if (window.location.pathname.includes('editor.html')) {
    setTimeout(simulateTyping, 1000);
  }

  // 处理新建项目卡片
  const newProjectCard = document.querySelector('.new-project');
  if (newProjectCard) {
    newProjectCard.addEventListener('click', function() {
      window.location.href = 'create.html';
    });
  }

  // 添加用户下拉菜单交互
  const userMenuTrigger = document.getElementById('userMenuTrigger');
  const userMenu = document.getElementById('userMenu');
  
  if (userMenuTrigger && userMenu) {
    userMenuTrigger.addEventListener('click', function() {
      userMenu.classList.toggle('active');
    });
    
    // 点击其他地方关闭菜单
    document.addEventListener('click', function(event) {
      if (!userMenuTrigger.contains(event.target) && !userMenu.contains(event.target)) {
        userMenu.classList.remove('active');
      }
    });
  }
}); 