import { defineConfig } from "vite";

// Ein einzelnes ES-Modul, das HA als Seitenleisten-Panel lädt
export default defineConfig({
  build: {
    lib: { entry: "src/hapanel-builder.ts", formats: ["es"], fileName: () => "hapanel-builder.js" },
    outDir: "../custom_components/hapanel/frontend",
    emptyOutDir: true,
    target: "es2021",
    minify: true,
    sourcemap: false,
  },
});
