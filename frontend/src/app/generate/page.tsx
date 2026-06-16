"use client";
import { useEffect, useState, useRef, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";

function GeneratePage() {
  const router = useRouter();
  const params = useSearchParams();
  const jobId = params.get("job") || "";
  const [status, setStatus] = useState("generating");
  const [progress, setProgress] = useState(0);
  const [step, setStep] = useState("Starting...");
  const [error, setError] = useState("");
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    if (!jobId) { router.push("/"); return; }

    intervalRef.current = setInterval(async () => {
      try {
        const res = await fetch(`/api/proxy/job/${jobId}`);
        const data = await res.json();
        setStatus(data.status);
        setProgress(data.progress || 0);
        setStep(data.step || "");
        if (data.error) setError(data.error);
        if (data.status === "done" || data.status === "error") {
          clearInterval(intervalRef.current!);
        }
      } catch {
        // network hiccup, keep polling
      }
    }, 2000);

    return () => { if (intervalRef.current) clearInterval(intervalRef.current); };
  }, [jobId, router]);

  const isDone = status === "done";
  const isError = status === "error";

  return (
    <div className="min-h-screen bg-[#0d0d0d] text-white flex flex-col">
      <header className="border-b border-[#2a2a2a] px-8 py-4 flex items-center justify-between">
        <span className="text-sm font-bold tracking-widest">YTAUTO</span>
        <span className="text-xs text-gray-500">Step 3 of 3</span>
      </header>

      <div className="flex-1 flex items-center justify-center px-6">
        <div className="w-full max-w-md text-center">
          {!isDone && !isError && (
            <>
              <div className="mb-8">
                <div className="w-20 h-20 rounded-full border-4 border-[#2a2a2a] border-t-blue-500 animate-spin mx-auto mb-6" />
                <h2 className="text-xl font-bold mb-2">Generating your video</h2>
                <p className="text-gray-400 text-sm">{step}</p>
              </div>

              <div className="bg-[#161616] rounded-full h-2 mb-3 overflow-hidden">
                <div
                  className="h-full bg-blue-500 rounded-full transition-all duration-500"
                  style={{ width: `${progress}%` }}
                />
              </div>
              <p className="text-xs text-gray-600">{progress}% complete</p>

              <div className="mt-8 bg-[#161616] border border-[#2a2a2a] rounded-xl p-4 text-left text-xs text-gray-500 space-y-1">
                <div className={`flex items-center gap-2 ${progress >= 5 ? "text-green-400" : ""}`}>
                  <span>{progress >= 5 ? "+" : "o"}</span> Voiceovers generated (edge-tts)
                </div>
                <div className={`flex items-center gap-2 ${progress >= 70 ? "text-green-400" : progress >= 20 ? "text-blue-400" : ""}`}>
                  <span>{progress >= 70 ? "+" : progress >= 20 ? "~" : "o"}</span> Images generated (Pollinations.ai)
                </div>
                <div className={`flex items-center gap-2 ${progress >= 100 ? "text-green-400" : progress >= 70 ? "text-blue-400" : ""}`}>
                  <span>{progress >= 100 ? "+" : progress >= 70 ? "~" : "o"}</span> Video assembled (MoviePy + ffmpeg)
                </div>
              </div>
            </>
          )}

          {isDone && (
            <>
              <div className="w-20 h-20 rounded-full bg-green-900/30 border border-green-500 flex items-center justify-center mx-auto mb-6">
                <svg className="w-8 h-8 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>
              <h2 className="text-2xl font-bold mb-2">Video ready!</h2>
              <p className="text-gray-400 text-sm mb-8">Your MP4 is assembled and ready to download.</p>
              <a
                href={`/api/proxy/download/${jobId}`}
                download="video.mp4"
                className="block w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 rounded-lg transition-colors mb-3"
              >
                Download MP4
              </a>
              <button
                onClick={() => router.push("/")}
                className="block w-full bg-[#161616] border border-[#2a2a2a] hover:border-gray-500 text-gray-300 font-semibold py-3 rounded-lg transition-colors"
              >
                Make another video
              </button>
            </>
          )}

          {isError && (
            <>
              <div className="w-20 h-20 rounded-full bg-red-900/30 border border-red-500 flex items-center justify-center mx-auto mb-6">
                <svg className="w-8 h-8 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </div>
              <h2 className="text-2xl font-bold mb-2">Generation failed</h2>
              <p className="text-gray-400 text-sm mb-2">{error}</p>
              <button
                onClick={() => router.push("/create")}
                className="mt-6 w-full bg-[#161616] border border-[#2a2a2a] hover:border-gray-500 text-gray-300 font-semibold py-3 rounded-lg transition-colors"
              >
                Go back and try again
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default function GeneratePageWrapper() {
  return (
    <Suspense>
      <GeneratePage />
    </Suspense>
  );
}
