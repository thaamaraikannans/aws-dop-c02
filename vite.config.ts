import fs from "node:fs";
import path from "node:path";
import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

function questionBankDataPlugin(): Plugin {
  const sourceJson = path.resolve(__dirname, "data/dop_c02_master_questions.json");
  return {
    name: "question-bank-data",
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        if (req.url?.endsWith("/data/dop_c02_master_questions.json")) {
          res.setHeader("Content-Type", "application/json; charset=utf-8");
          fs.createReadStream(sourceJson).pipe(res);
          return;
        }
        next();
      });
    },
    closeBundle() {
      const outDir = path.resolve(__dirname, "dist/data");
      fs.mkdirSync(outDir, { recursive: true });
      fs.copyFileSync(sourceJson, path.join(outDir, "dop_c02_master_questions.json"));
    },
  };
}

export default defineConfig({
  base: "/aws-dop-c02/",
  plugins: [react(), tailwindcss(), questionBankDataPlugin()],
});
