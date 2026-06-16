"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

interface Section {
  rank: number;
  label: string;
  narration: string;
  image_prompt: string;
}

export default function CreatePage() {
  const router = useRouter();
  const [jobId, setJobId] = useState("");
  const [title, setTitle] = useState("");
  const [sections, setSections] = useState<Section[]>([]);
  const [template, setTemplate] = useState("");
  const [voice, setVoice] = useState("male_us");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const raw = sessionStorage.getItem("ytauto_job");
    if (!raw) { router.push("/"); return; }
    const data = JSON.parse(raw);
    setJobId(data.job_id);
    setTitle(data.script?.title || "");
    setSections(data.script?.sections || []);
    setTemplate(data.template || "pov_ranking");
    setVoice(data.voice || "male_us");
  }, [router]);

  function updateSection(i: number, field: keyof Section, value: string) {
    setSections((prev) => prev.map((s, idx) => idx === i ? { ...s, [field]: value } : s));
  }

  async function handleGenerate() {
    setError("");
    setLoading(true);
    try {
      const res = await fetch("/api/proxy/generate-video", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ job_id: jobId, sections, template, voice }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Failed to start generation");
      }
      router.push(`/generate?job=${jobId}`);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Something went wrong");
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-[#0d0d0d] text-white">
      <header className="border-b border-[#2a2a2a] px-8 py-4 flex items-center justify-between">
        <span className="text-sm font-bold tracking-widest">YTAUTO</span>
        <div className="flex items-center gap-4">
          <button onClick={() => router.push("/")} className="text-xs text-gray-500 hover:text-white transition-colors">
            Back
          </button>
          <button
            onClick={handleGenerate}
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-xs font-semibold px-5 py-2 rounded-lg transition-colors"
          >
            {loading ? "Starting..." : "Generate Video"}
          </button>
        </div>
      </header>

      <div className="max-w-3xl mx-auto px-6 py-10">
        <div className="mb-2 text-xs text-gray-500 uppercase tracking-widest">Step 2 of 3</div>
        <h1 className="text-2xl font-bold mb-1">Review your script</h1>
        <p className="text-gray-400 text-sm mb-8">Edit any section before generating. Each section becomes one video clip with AI image + voiceover.</p>

        <div className="mb-6">
          <label className="block text-xs text-gray-400 uppercase tracking-widest mb-2">Video title</label>
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full bg-[#161616] border border-[#2a2a2a] rounded-lg px-4 py-3 text-sm text-white focus:outline-none focus:border-blue-500"
          />
        </div>

        <div className="space-y-4">
          {sections.map((s, i) => (
            <div key={i} className="bg-[#161616] border border-[#2a2a2a] rounded-xl p-5">
              <div className="flex items-center gap-3 mb-4">
                <span className="w-7 h-7 rounded-full bg-[#2a2a2a] text-xs font-bold flex items-center justify-center text-gray-300">
                  {s.rank}
                </span>
                <input
                  value={s.label}
                  onChange={(e) => updateSection(i, "label", e.target.value)}
                  className="flex-1 bg-transparent text-sm font-semibold text-white border-b border-transparent hover:border-[#2a2a2a] focus:border-blue-500 focus:outline-none py-0.5"
                />
              </div>

              <div className="mb-3">
                <label className="block text-[10px] text-gray-600 uppercase tracking-widest mb-1">Narration</label>
                <textarea
                  value={s.narration}
                  onChange={(e) => updateSection(i, "narration", e.target.value)}
                  rows={3}
                  className="w-full bg-[#0d0d0d] border border-[#2a2a2a] rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-blue-500 resize-none"
                />
              </div>

              <div>
                <label className="block text-[10px] text-gray-600 uppercase tracking-widest mb-1">Image prompt</label>
                <textarea
                  value={s.image_prompt}
                  onChange={(e) => updateSection(i, "image_prompt", e.target.value)}
                  rows={2}
                  className="w-full bg-[#0d0d0d] border border-[#2a2a2a] rounded-lg px-3 py-2 text-xs text-gray-500 focus:outline-none focus:border-blue-500 resize-none font-mono"
                />
              </div>
            </div>
          ))}
        </div>

        {error && <p className="text-red-400 text-sm mt-4">{error}</p>}

        <div className="mt-8">
          <button
            onClick={handleGenerate}
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-semibold py-3 rounded-lg transition-colors"
          >
            {loading ? "Starting generation..." : "Generate Video"}
          </button>
          <p className="text-xs text-gray-600 text-center mt-3">
            This will generate {sections.length} images + voiceovers and assemble them into an MP4
          </p>
        </div>
      </div>
    </div>
  );
}
