/**
 * SimForge V16 — 前端逻辑
 * 个人知识库：简化版，用户选择文件夹，AI按需读取
 */

const API_BASE = 'http://127.0.0.1:8765/api';

// 状态管理
const state = {
  currentView: 'chat',
  currentKnowledgeBase: null,
  messages: [],
  config: null,
  availableModels: [],
  selectedModel: null,
};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
  initNavigation();
  initChat();
  initKnowledge();
  initSettings();
  loadConfig();
  loadModels();
});

// 导航
function initNavigation() {
  const navItems = document.querySelectorAll('.nav-item');
  navItems.forEach(item => {
    item.addEventListener('click', () => {
      const view = item.dataset.view;
      switchView(view);
    });
  });
}

function switchView(viewName) {
  // 更新导航状态
  document.querySelectorAll('.nav-item').forEach(item => {
    item.classList.toggle('active', item.dataset.view === viewName);
  });

  // 更新视图
  document.querySelectorAll('.view').forEach(view => {
    view.classList.toggle('active', view.id === `view-${viewName}`);
  });

  state.currentView = viewName;
}

// 对话功能
function initChat() {
  const input = document.getElementById('user-input');
  const sendBtn = document.getElementById('btn-send');
  const newChatBtn = document.getElementById('btn-new-chat');
  const charCount = document.getElementById('char-count');

  // 自动调整输入框高度
  input.addEventListener('input', () => {
    input.style.height = 'auto';
    input.style.height = input.scrollHeight + 'px';

    const length = input.value.length;
    charCount.textContent = `${length} / 4000`;
    sendBtn.disabled = length === 0;
  });

  // 发送消息
  sendBtn.addEventListener('click', () => sendMessage());
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // 新对话
  newChatBtn.addEventListener('click', () => {
    state.messages = [];
    renderMessages();
  });
}

async function sendMessage() {
  const input = document.getElementById('user-input');
  const content = input.value.trim();

  if (!content) return;

  // 添加用户消息
  state.messages.push({ role: 'user', content });
  renderMessages();

  // 清空输入框
  input.value = '';
  input.style.height = 'auto';
  document.getElementById('char-count').textContent = '0 / 4000';
  document.getElementById('btn-send').disabled = true;

  // 显示加载状态
  addLoadingMessage();

  try {
    const response = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        messages: state.messages,
        knowledge_base: state.currentKnowledgeBase,
        model: state.selectedModel,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'API 请求失败');
    }

    const data = await response.json();
    removeLoadingMessage();

    // 添加助手消息
    state.messages.push({ role: 'assistant', content: data.content });
    renderMessages();
  } catch (error) {
    removeLoadingMessage();
    showError('发送消息失败：' + error.message);
  }
}

function renderMessages() {
  const container = document.getElementById('messages');
  const welcomeMsg = container.querySelector('.welcome-message');

  if (state.messages.length === 0) {
    if (welcomeMsg) welcomeMsg.style.display = 'block';
    return;
  }

  if (welcomeMsg) welcomeMsg.style.display = 'none';

  // 清空现有消息（保留欢迎消息）
  const existingMessages = container.querySelectorAll('.message');
  existingMessages.forEach(msg => msg.remove());

  // 渲染所有消息
  state.messages.forEach(msg => {
    const messageEl = document.createElement('div');
    messageEl.className = `message ${msg.role}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = msg.role === 'user' ? '👤' : '🤖';

    const content = document.createElement('div');
    content.className = 'message-content';
    content.textContent = msg.content;

    messageEl.appendChild(avatar);
    messageEl.appendChild(content);
    container.appendChild(messageEl);
  });

  // 滚动到底部
  container.scrollTop = container.scrollHeight;
}

function addLoadingMessage() {
  const container = document.getElementById('messages');
  const loadingEl = document.createElement('div');
  loadingEl.className = 'message assistant loading-message';
  loadingEl.innerHTML = `
    <div class="message-avatar">🤖</div>
    <div class="message-content">正在思考...</div>
  `;
  container.appendChild(loadingEl);
  container.scrollTop = container.scrollHeight;
}

function removeLoadingMessage() {
  const loading = document.querySelector('.loading-message');
  if (loading) loading.remove();
}

// 知识库功能
function initKnowledge() {
  // 标签切换
  const tabBtns = document.querySelectorAll('.tab-btn');
  tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const tab = btn.dataset.tab;
      switchKnowledgeTab(tab);
    });
  });

  // 选择知识库文件夹
  const selectBtn = document.getElementById('btn-select-kb');
  selectBtn.addEventListener('click', async () => {
    const folderPath = await window.electronAPI.selectFolder();
    if (folderPath) {
      await addKnowledgeBase(folderPath);
    }
  });

  // 返回按钮
  const backBtn = document.getElementById('btn-back');
  backBtn.addEventListener('click', () => {
    document.getElementById('doc-viewer').style.display = 'none';
  });

  // 加载知识库列表
  loadKnowledgeBases();
}

function switchKnowledgeTab(tabName) {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.tab === tabName);
  });

  document.querySelectorAll('.knowledge-tab-content').forEach(content => {
    content.classList.toggle('active', content.id === `tab-${tabName}`);
  });
}

async function loadKnowledgeBases() {
  try {
    const response = await fetch(`${API_BASE}/knowledge-bases`);
    const kbs = await response.json();

    const personalList = document.getElementById('personal-kb-list');
    personalList.innerHTML = '';

    if (kbs.length === 0) {
      personalList.innerHTML = `
        <div class="empty-state">
          <p>请选择一个文件夹作为您的知识库</p>
          <p class="tip">支持 .md、.txt、.pdf 等格式的文档</p>
        </div>
      `;
      return;
    }

    kbs.forEach(kb => {
      if (kb.type === 'personal') {
        renderKnowledgeBase(kb, personalList);
      }
    });
  } catch (error) {
    console.error('加载知识库失败:', error);
  }
}

function renderKnowledgeBase(kb, container) {
  const kbEl = document.createElement('div');
  kbEl.className = 'kb-item';
  kbEl.innerHTML = `
    <div class="kb-item-title">${kb.name}</div>
    <div class="kb-item-meta">${kb.path}</div>
  `;
  kbEl.addEventListener('click', () => loadKnowledgeBaseFiles(kb));
  container.appendChild(kbEl);
}

async function addKnowledgeBase(folderPath) {
  const name = folderPath.split(/[/\\]/).pop();

  try {
    await fetch(`${API_BASE}/knowledge-bases`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name,
        path: folderPath,
        type: 'personal',
      }),
    });

    document.getElementById('kb-path').textContent = folderPath;
    await loadKnowledgeBases();
  } catch (error) {
    showError('添加知识库失败：' + error.message);
  }
}

async function loadKnowledgeBaseFiles(kb) {
  try {
    const response = await fetch(`${API_BASE}/knowledge-bases/${kb.name}/files`);
    const files = await response.json();

    const personalList = document.getElementById('personal-kb-list');
    personalList.innerHTML = '';

    if (files.length === 0) {
      personalList.innerHTML = `
        <div class="empty-state">
          <p>该知识库中没有支持的文档</p>
        </div>
      `;
      return;
    }

    files.forEach(file => {
      const fileEl = document.createElement('div');
      fileEl.className = 'kb-item';
      fileEl.innerHTML = `
        <div class="kb-item-title">${file.name}</div>
        <div class="kb-item-meta">${formatFileSize(file.size)}</div>
      `;
      fileEl.addEventListener('click', () => viewDocument(kb.name, file.name));
      personalList.appendChild(fileEl);
    });
  } catch (error) {
    showError('加载文件列表失败：' + error.message);
  }
}

async function viewDocument(kbName, fileName) {
  try {
    const response = await fetch(`${API_BASE}/knowledge-bases/${kbName}/files/${fileName}`);
    const data = await response.json();

    document.getElementById('doc-title').textContent = fileName;
    document.getElementById('doc-content').textContent = data.content;
    document.getElementById('doc-viewer').style.display = 'flex';
  } catch (error) {
    showError('读取文档失败：' + error.message);
  }
}

// 设置功能
function initSettings() {
  const saveBtn = document.getElementById('btn-save-api');
  const testBtn = document.getElementById('btn-test-api');

  saveBtn.addEventListener('click', saveAPIConfig);
  testBtn.addEventListener('click', testAPIConnection);
}

async function loadConfig() {
  try {
    const response = await fetch(`${API_BASE}/config`);
    state.config = await response.json();

    if (state.config.api) {
      document.getElementById('api-key').value = state.config.api.api_key || '';
      document.getElementById('api-base-url').value = state.config.api.base_url || '';
      document.getElementById('api-model').value = state.config.api.model || '';

      // 设置默认选中的模型
      state.selectedModel = state.config.api.model;

      // 如果配置为只读，禁用输入框和保存按钮
      if (state.config.api.readonly) {
        document.getElementById('api-key').disabled = true;
        document.getElementById('api-base-url').disabled = true;
        document.getElementById('api-model').disabled = true;
        document.getElementById('btn-save-api').disabled = true;
        document.getElementById('btn-save-api').textContent = 'API 配置已锁定';
      }
    }
  } catch (error) {
    console.error('加载配置失败:', error);
  }
}

async function loadModels() {
  try {
    const response = await fetch(`${API_BASE}/models`);
    const data = await response.json();
    state.availableModels = data.models || [];
  } catch (error) {
    console.error('加载模型列表失败:', error);
  }
}

async function saveAPIConfig() {
  // V16: API 配置已固定，不允许修改
  showError('API 配置已锁定，无法修改');
  return;
}

async function testAPIConnection() {
  try {
    // 发送一个测试消息
    const response = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        messages: [{ role: 'user', content: '你好' }],
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'API 连接失败');
    }

    showSuccess('API 连接测试成功！');
  } catch (error) {
    showError('API 连接测试失败：' + error.message);
  }
}

// 工具函数
function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

function showError(message) {
  alert('错误：' + message);
}

function showSuccess(message) {
  alert(message);
}
