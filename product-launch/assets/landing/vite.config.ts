import { defineConfig } from 'vite';

// Same build works at / and at /<repo>/ on GitHub Pages: set SITE_BASE=/<repo>/ in CI.
export default defineConfig({
  base: process.env.SITE_BASE || './',
});
