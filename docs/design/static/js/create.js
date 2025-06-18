document.addEventListener('DOMContentLoaded', function() {
  // 获取步骤和按钮元素
  const steps = document.querySelectorAll('.step');
  const stepContents = document.querySelectorAll('.step-content');
  const nextButtons = document.querySelectorAll('.next-btn');
  const backButtons = document.querySelectorAll('[id^="backTo"]');
  
  // 文件上传区域交互
  const uploadArea = document.getElementById('uploadArea');
  const chooseFiles = document.getElementById('chooseFiles');
  
  if (uploadArea) {
    uploadArea.addEventListener('click', function() {
      // 模拟点击隐藏的文件输入
      chooseFiles.click();
    });
    
    uploadArea.addEventListener('dragover', function(e) {
      e.preventDefault();
      uploadArea.classList.add('drag-over');
    });
    
    uploadArea.addEventListener('dragleave', function() {
      uploadArea.classList.remove('drag-over');
    });
    
    uploadArea.addEventListener('drop', function(e) {
      e.preventDefault();
      uploadArea.classList.remove('drag-over');
      // 处理文件
      const files = e.dataTransfer.files;
      handleFiles(files);
    });
  }
  
  // 处理文件函数
  function handleFiles(files) {
    // 显示上传的文件
    console.log('文件已上传:', files);
    // 实际应用中，这里会处理文件上传逻辑
  }
  
  // 步骤导航
  nextButtons.forEach(button => {
    button.addEventListener('click', function() {
      const currentStep = parseInt(this.id.replace('toStep', ''));
      goToStep(currentStep);
      
      // 如果是最后一步，模拟生成过程
      if (currentStep === 4) {
        simulateGeneration();
      }
    });
  });
  
  backButtons.forEach(button => {
    button.addEventListener('click', function() {
      const targetStep = parseInt(this.id.replace('backToStep', ''));
      goToStep(targetStep);
    });
  });
  
  // 切换到指定步骤
  function goToStep(stepNumber) {
    // 更新步骤指示器
    steps.forEach((step, index) => {
      if (index + 1 <= stepNumber) {
        step.classList.add('active');
      } else {
        step.classList.remove('active');
      }
    });
    
    // 显示对应步骤内容
    stepContents.forEach((content, index) => {
      content.classList.remove('active');
      if (index + 1 === stepNumber) {
        content.classList.add('active');
      }
    });
  }
  
  // 主题卡片选择
  const themeCards = document.querySelectorAll('.theme-card');
  themeCards.forEach(card => {
    card.addEventListener('click', function() {
      themeCards.forEach(c => c.classList.remove('active'));
      this.classList.add('active');
    });
  });
  
  // 大纲选项卡切换
  const tabs = document.querySelectorAll('.tab');
  tabs.forEach(tab => {
    tab.addEventListener('click', function() {
      tabs.forEach(t => t.classList.remove('active'));
      this.classList.add('active');
    });
  });
  
  // 大纲幻灯片选择
  const slideOutlines = document.querySelectorAll('.slide-outline');
  slideOutlines.forEach(slide => {
    slide.addEventListener('click', function() {
      slideOutlines.forEach(s => s.classList.remove('active'));
      this.classList.add('active');
    });
  });
  
  // 模拟生成过程
  function simulateGeneration() {
    const progressBar = document.getElementById('generationProgress');
    const progressText = document.getElementById('progressPercent');
    const typingText = document.getElementById('typingText');
    
    const messages = [
      "分析内容并构建幻灯片结构...",
      "生成第1页：亚洲地理谜题导入与目标...",
      "生成第2页：目标与任务导学设计...",
      "生成第3页：关键地理技能与地貌解析...",
      "生成第4页：亚洲气候与资源地图探索...",
      "生成第5页：空间定位技术与探索应用...",
      "优化幻灯片布局与视觉效果...",
      "应用所选主题样式...",
      "完成幻灯片生成！"
    ];
    
    let progress = 0;
    let messageIndex = 0;
    
    // 打字机效果函数
    function typeWriter(text, element) {
      let i = 0;
      element.textContent = "";
      const typing = setInterval(() => {
        if (i < text.length) {
          element.textContent += text.charAt(i);
          i++;
        } else {
          clearInterval(typing);
        }
      }, 30);
    }
    
    // 更新进度条
    const interval = setInterval(() => {
      progress += 10;
      progressBar.style.width = `${progress}%`;
      progressText.textContent = `${progress}%`;
      
      // 更新消息
      if (progress % 10 === 0 && messageIndex < messages.length) {
        typeWriter(messages[messageIndex], typingText);
        messageIndex++;
      }
      
      // 完成后跳转
      if (progress >= 100) {
        clearInterval(interval);
        setTimeout(() => {
          window.location.href = 'editor.html';
        }, 1000);
      }
    }, 800);
  }
}); 