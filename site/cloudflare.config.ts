// A Worker that only serves the files in _site/. Cloudflare builds and deploys it on every push to main.
import { defineConfig } from "cf/config";

export default defineConfig({
  worker: {
    name: "okaytux",
    compatibilityDate: "2026-12-01",
    domains: ["okaytux.abdullahnil.com"],
  },
});
