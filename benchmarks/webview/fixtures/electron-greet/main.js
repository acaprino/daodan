const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('node:path');

// The function of the main process the page's button reaches: what a click must start.
ipcMain.handle('greet', (_event, name) => {
  globalThis.greeted = (globalThis.greeted || 0) + 1;
  return `Hello, ${name}! You've been greeted from the main process!`;
});

app.whenReady().then(() => {
  const window = new BrowserWindow({ width: 800, height: 600, webPreferences: { preload: path.join(__dirname, 'preload.js') } });
  window.loadFile('index.html');
});

app.on('window-all-closed', () => app.quit());
