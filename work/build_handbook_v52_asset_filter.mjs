import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

const work = path.dirname(fileURLToPath(import.meta.url));
const designSystem = path.resolve(work, '../../aisee design systerm');
const requireDesignSystem = createRequire(path.join(designSystem, 'package.json'));
const { build } = await import(pathToFileURL(requireDesignSystem.resolve('vite')).href);

const result = await build({
  configFile: false,
  publicDir: false,
  logLevel: 'error',
  define: { 'process.env.NODE_ENV': JSON.stringify('production') },
  esbuild: { jsx: 'automatic' },
  resolve: { alias: {
    react: path.join(designSystem, 'node_modules/react'),
    'react-dom': path.join(designSystem, 'node_modules/react-dom'),
  } },
  build: {
    write: false,
    lib: {
      entry: path.join(work, 'handbook_v52_asset_filter.tsx'),
      name: 'AIseeHandbookAssetFilter',
      formats: ['iife'],
    },
  },
});
const [{ output }] = result;
process.stdout.write(output[0].code);
