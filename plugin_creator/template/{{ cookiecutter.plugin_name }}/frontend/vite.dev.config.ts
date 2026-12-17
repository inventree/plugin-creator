// Primary vite config - we extend this for dev mode
import { defineConfig } from 'vite'
import { viteExternalsPlugin } from 'vite-plugin-externals'
import viteConfig, { externalLibs } from './vite.config'
import InventreeHmrPlugin from '@inventreedb/ui/vite';

import react from "@vitejs/plugin-react-swc"
{% if cookiecutter.frontend.translation -%}
import { lingui } from "@lingui/vite-plugin"
{%- endif %}


/**
 * Vite config to run the frontend plugin in development mode.
 * 
 * This allows the plugin developer to "live reload" their plugin code,
 * without having to rebuild and reinstall the plugin each time.
 * 
 * This is a very minimal config, and is not meant to be used for production builds.
 * Refer to vite.config.ts for the production build config.
 */
export default defineConfig((cfg) => {

  const config = {
    ...viteConfig,
    resolve: {},
    server: {
      port: 5174,  // Default port for plugins
      strictPort: true,
      cors: {   
        preflightContinue: true,
        origin: '*',  // Allow all origins for development
      }
    },
  };
  
  // Override specific options for development
  delete config.esbuild;
  delete config.optimizeDeps;

  config.plugins = [
    {% if cookiecutter.frontend.translation -%}
    lingui(),
    {%- endif %}
    // Share the "fast refresh" runtime of the InvenTree frontend server,
    // so that changes to the plugin code are shown without reloading the page
    react({
      {% if cookiecutter.frontend.translation -%}
      plugins: [["@lingui/swc-plugin", {}]],
      {%- endif %}
      reactRefreshHost: 'http://localhost:5173',
    }),
    viteExternalsPlugin(externalLibs),
    InventreeHmrPlugin(),
  ];

  return config;
});
