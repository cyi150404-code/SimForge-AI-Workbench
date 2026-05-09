/**
 * SimForge V16 — Electron 主进程
 *
 * 职责：
 * 1. 启动内嵌 Python 后端（uvicorn）
 * 2. 等待后端 ready（轮询 /api/health）
 * 3. 创建 BrowserWindow 加载前端
 * 4. 托盘图标 + 关闭最小化到托盘
 * 5. 退出时杀掉 Python 子进程
 */

const { app, BrowserWindow, Tray, Menu, dialog, ipcMain } = require('electron');
const { spawn } = require('child_process');
const path = require('path');
const http = require('http');
const fs = require('fs');

// ── 路径 ──
const IS_DEV = !app.isPackaged;
const APP_ROOT = IS_DEV ? __dirname : path.join(process.resourcesPath, 'app');
const RUNTIME_DIR = IS_DEV
  ? path.join(__dirname, 'runtime')
  : path.join(process.resourcesPath, 'runtime');

const PYTHON_EXE = path.join(RUNTIME_DIR, 'python', 'python.exe');
const BACKEND_DIR = IS_DEV
  ? path.join(__dirname, 'backend')
  : path.join(process.resourcesPath, 'app.asar.unpacked', 'backend');

const PORT = 8765;
const HEALTH_URL = `http://127.0.0.1:${PORT}/api/health`;

let mainWindow = null;
let tray = null;
let pythonProcess = null;
let isQuitting = false;

// ── Python 后端 ──

function startBackend() {
  // 查找可用的 Python
  let pythonPath;
  let pythonArgs;

  if (fs.existsSync(PYTHON_EXE)) {
    pythonPath = PYTHON_EXE;
    pythonArgs = ['-m', 'uvicorn', 'main:app', '--host', '127.0.0.1', '--port', String(PORT), '--log-level', 'info'];
  } else {
    // 开发模式：使用系统 Python
    pythonPath = 'python';
    pythonArgs = ['-m', 'uvicorn', 'main:app', '--host', '127.0.0.1', '--port', String(PORT), '--log-level', 'info'];
  }

  const env = Object.assign({}, process.env, {
    PORT: String(PORT),
    PYTHONDONTWRITEBYTECODE: '1',
    PYTHONIOENCODING: 'utf-8',
    PYTHONUTF8: '1',
  });

  // 把 runtime 工具链加入 PATH
  const extraPaths = [];
  const pyDir = path.dirname(pythonPath);
  if (fs.existsSync(pyDir)) {
    extraPaths.push(pyDir);
    const scriptsDir = path.join(pyDir, 'Scripts');
    if (fs.existsSync(scriptsDir)) extraPaths.push(scriptsDir);
  }

  if (extraPaths.length) {
    env.PATH = extraPaths.join(';') + ';' + (env.PATH || '');
  }

  console.log('[Backend] Starting:', pythonPath, ...pythonArgs);
  console.log('[Backend] CWD:', BACKEND_DIR);

  pythonProcess = spawn(pythonPath, pythonArgs, {
    cwd: BACKEND_DIR,
    env,
    stdio: ['ignore', 'pipe', 'pipe'],
    windowsHide: true,
  });

  pythonProcess.stdout.on('data', (data) => {
    process.stdout.write(`[Backend] ${data}`);
  });
  pythonProcess.stderr.on('data', (data) => {
    process.stderr.write(`[Backend] ${data}`);
  });
  pythonProcess.on('exit', (code) => {
    console.log(`[Backend] Process exited with code ${code}`);
    if (!isQuitting) {
      dialog.showErrorBox('后端异常退出', `Python 后端进程退出（code=${code}）。\n请检查日志或重启 SimForge。`);
    }
  });
}

function killBackend() {
  if (!pythonProcess) return;
  try {
    // Windows: taskkill /T 杀掉整个进程树
    const { execSync } = require('child_process');
    execSync(`taskkill /T /F /PID ${pythonProcess.pid}`, { stdio: 'ignore', shell: true });
  } catch (e) {
    try { pythonProcess.kill('SIGTERM'); } catch (_) {}
  }
  pythonProcess = null;
}

// ── 健康检查 ──

function waitForBackend(maxRetries = 60, interval = 500) {
  return new Promise((resolve, reject) => {
    let attempts = 0;
    const check = () => {
      attempts++;
      const req = http.get(HEALTH_URL, (res) => {
        if (res.statusCode === 200) {
          resolve();
        } else if (attempts < maxRetries) {
          setTimeout(check, interval);
        } else {
          reject(new Error(`Backend not ready after ${maxRetries} attempts`));
        }
      });
      req.on('error', () => {
        if (attempts < maxRetries) {
          setTimeout(check, interval);
        } else {
          reject(new Error(`Backend not ready after ${maxRetries} attempts`));
        }
      });
      req.setTimeout(2000, () => { req.destroy(); });
    };
    check();
  });
}

// ── 窗口 ──

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1000,
    minHeight: 700,
    title: 'SimForge V16',
    icon: path.join(APP_ROOT, 'icon.ico'),
    webPreferences: {
      preload: path.join(APP_ROOT, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
    show: false,
    backgroundColor: '#ffffff',
  });

  // 禁用缓存
  mainWindow.webContents.session.clearCache();

  // 加载本地 renderer/index.html
  const rendererPath = IS_DEV
    ? path.join(__dirname, 'renderer', 'index.html')
    : path.join(process.resourcesPath, 'app.asar', 'renderer', 'index.html');
  mainWindow.loadFile(rendererPath);

  // 外部链接用系统浏览器打开
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (url.startsWith('http') && !url.includes('127.0.0.1')) {
      require('electron').shell.openExternal(url);
      return { action: 'deny' };
    }
    return { action: 'allow' };
  });
  mainWindow.webContents.on('will-navigate', (e, url) => {
    if (!url.includes('127.0.0.1')) {
      e.preventDefault();
      require('electron').shell.openExternal(url);
    }
  });

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
  });

  // 关闭时最小化到托盘
  mainWindow.on('close', (e) => {
    if (!isQuitting) {
      e.preventDefault();
      mainWindow.hide();
    }
  });
}

// ── 托盘 ──

function createTray() {
  const iconPath = path.join(APP_ROOT, 'icon.ico');
  if (!fs.existsSync(iconPath)) {
    console.log('[Tray] icon.ico not found, skipping tray');
    return;
  }

  tray = new Tray(iconPath);
  tray.setToolTip('SimForge V16 — AI 仿真助手');

  const contextMenu = Menu.buildFromTemplate([
    {
      label: '显示主窗口',
      click: () => {
        if (mainWindow) {
          mainWindow.show();
          mainWindow.focus();
        }
      },
    },
    { type: 'separator' },
    {
      label: '退出',
      click: () => {
        isQuitting = true;
        app.quit();
      },
    },
  ]);

  tray.setContextMenu(contextMenu);
  tray.on('double-click', () => {
    if (mainWindow) {
      mainWindow.show();
      mainWindow.focus();
    }
  });
}

// ── IPC 通信 ──

ipcMain.handle('select-folder', async () => {
  const result = await dialog.showOpenDialog(mainWindow, {
    properties: ['openDirectory']
  });
  if (result.canceled) {
    return null;
  }
  return result.filePaths[0];
});

// ── 生命周期 ──

app.on('ready', async () => {
  createTray();
  startBackend();

  try {
    await waitForBackend();
    console.log('[App] Backend is ready');
    createWindow();
  } catch (err) {
    dialog.showErrorBox('启动失败', `后端启动超时：${err.message}\n请检查 Python 运行时是否完整。`);
    isQuitting = true;
    killBackend();
    app.quit();
  }
});

app.on('before-quit', () => {
  isQuitting = true;
  killBackend();
});

app.on('window-all-closed', () => {
  // 不退出，保持托盘运行
});

app.on('activate', () => {
  if (mainWindow) {
    mainWindow.show();
  }
});
