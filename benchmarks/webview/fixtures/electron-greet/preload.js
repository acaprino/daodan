const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', { greet: name => ipcRenderer.invoke('greet', name) });
