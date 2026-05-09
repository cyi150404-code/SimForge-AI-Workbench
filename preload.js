/**
 * SimForge V16 — Preload Script
 *
 * 暴露安全的 API 给渲染进程
 */

const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  // 选择文件夹
  selectFolder: () => ipcRenderer.invoke('select-folder'),

  // 获取版本信息
  getVersion: () => '16.0.0',

  // 平台信息
  platform: process.platform,
});
