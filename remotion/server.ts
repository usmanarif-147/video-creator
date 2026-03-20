import express, { Request, Response } from "express";
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
import path from "path";
import { v4 as uuidv4 } from "uuid";
import { RenderPayload } from "./src/types";

const app = express();
app.use(express.json({ limit: "50mb" }));

interface RenderJob {
  status: "rendering" | "completed" | "failed";
  progress: number;
  outputPath?: string;
  error?: string;
}

const jobs = new Map<string, RenderJob>();
let bundlePromise: Promise<string> | null = null;

function getBundleUrl(): Promise<string> {
  if (!bundlePromise) {
    console.log("Bundling Remotion project...");
    bundlePromise = bundle({
      entryPoint: path.resolve(__dirname, "src/index.ts"),
      webpackOverride: (config) => config,
    }).then((url) => {
      console.log("Bundle complete:", url);
      return url;
    }).catch((err) => {
      console.error("Bundle failed:", err);
      bundlePromise = null;
      throw err;
    });
  }
  return bundlePromise;
}

app.get("/health", (_req: Request, res: Response) => {
  res.json({ status: "ok" });
});

app.post("/render", async (req: Request, res: Response) => {
  const payload: RenderPayload = req.body;
  const jobId = uuidv4();

  jobs.set(jobId, {
    status: "rendering",
    progress: 0,
  });

  res.json({ jobId });

  // Run render asynchronously
  (async () => {
    try {
      const bundleUrl = await getBundleUrl();

      const composition = await selectComposition({
        serveUrl: bundleUrl,
        id: "VideoCreator",
        inputProps: payload as unknown as Record<string, unknown>,
        browserExecutable: process.env.CHROMIUM_PATH,
      });

      await renderMedia({
        composition,
        serveUrl: bundleUrl,
        codec: "h264",
        imageFormat: "jpeg",
        outputLocation: payload.outputPath,
        inputProps: payload as unknown as Record<string, unknown>,
        browserExecutable: process.env.CHROMIUM_PATH,
        onProgress: ({ progress }) => {
          const job = jobs.get(jobId);
          if (job) {
            job.progress = Math.round(progress * 100);
          }
        },
      });

      const job = jobs.get(jobId);
      if (job) {
        job.status = "completed";
        job.progress = 100;
        job.outputPath = payload.outputPath;
      }
      console.log(`Render ${jobId} completed: ${payload.outputPath}`);
    } catch (err: any) {
      const job = jobs.get(jobId);
      if (job) {
        job.status = "failed";
        job.error = err.message || String(err);
      }
      console.error(`Render ${jobId} failed:`, err);
    }
  })();
});

app.get("/render/:jobId/status", (req: Request, res: Response) => {
  const { jobId } = req.params;
  const job = jobs.get(jobId);

  if (!job) {
    res.status(404).json({ error: "Job not found" });
    return;
  }

  res.json({
    status: job.status,
    progress: job.progress,
    outputPath: job.outputPath,
    error: job.error,
  });
});

const PORT = process.env.PORT || 3100;

// Pre-bundle on startup
getBundleUrl().catch((err) => {
  console.error("Initial bundling failed, will retry on first render:", err);
});

app.listen(PORT, () => {
  console.log(`Remotion render server listening on port ${PORT}`);
});
