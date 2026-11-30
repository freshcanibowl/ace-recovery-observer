import { defineConfig } from 'vite';

export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes('/node_modules/')) return;
          const firebaseGroup = [
            ['firebase-ai', ['/firebase/ai/', '/@firebase/ai/']],
            ['firebase-appcheck', ['/firebase/app-check/', '/@firebase/app-check/']],
            ['firebase-auth', ['/firebase/auth/', '/@firebase/auth/']],
            ['firebase-firestore', ['/firebase/firestore/', '/@firebase/firestore/']],
            ['firebase-remote-config', ['/firebase/remote-config/', '/@firebase/remote-config/']],
          ];
          for (const [name, markers] of firebaseGroup) {
            if (markers.some((marker) => id.includes(marker))) return name;
          }
          if (id.includes('/@firebase/')) return 'firebase-core';
        },
      },
    },
  },
});
