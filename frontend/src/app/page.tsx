"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";

const VOICES = [
  { id: "male_us",   label: "Guy — US Male" },
  { id: "female_us", label: "Jenny — US Female" },
  { id: "male_uk",   label: "Ryan — UK Male" },
  { id: "female_uk", label: "Sonia — UK Female" },
  { id: "male_au",   label: "William — AU Male" },
];

interface Section {
  rank: number;
  label: string;
  narration: string;
}

function emptySection(rank: number): Section {
  return { rank, label: "", narration: "" };
}

export default function HomePage() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [voice, setVoice] = useState("male_us");
  const [sections, setSections] = useState<Section[]>([
    emptySection(1),
    emptySection(2),
    emptySection(3),
  ]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function addSection() {
    setSections((prev) => [...prev, emptySection(prev.length + 1)]);
  }

  function removeSection(i: number) {
    setSections((prev) =>
      prev.filter((_, idx) => idx !== i).map((s, idx) => ({ ...s, rank: idx + 1 }))
    );
  }

  function updateSection(i: number, field: keyof Section, value: string) {
    setSections((prev) =>
      prev.map((s, idx) => (idx === i ? { ...s, [field]: value } : s))
    );
  }

  async function handleGenerate() {
    if (!title.trim()) { setError("Enter a video title."); return; }
    if (sections.some((s) => !s.label.trim() || !s.narration.trim())) {
      setError("Fill in every section — both the name and the narration.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      const res = await fetch("/api/proxy/create-job", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, sections, voice }),
      });
      const raw = await res.text();
      let data: { job_id?: string; detail?: string };
      try { data = JSON.parse(raw); } catch { throw new Error(raw); }
      if (!res.ok) throw new Error(data.detail || "Failed to create job");

      // Kick off video generation immediately
      const genRes = await fetch("/api/proxy/generate-video", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ job_id: data.job_id, sections, voice }),
      });
      const genRaw = await genRes.text();
      let genData: { job_id?: string; detail?: string };
      try { genData = JSON.parse(genRaw); } catch { throw new Error(genRaw); }
      if (!genRes.ok) throw new Error(genData.detail || "Failed to start generation");

      router.push(`/generate?job=${data.job_id}`);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Something went wrong");
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-[#0d0d0d] text-white">
      <header className="border-b border-[#2a2a2a] px-8 py-4 flex items-center justify-between">
        <span className="text-sm font-bold tracking-widest">YTAUTO</span>
        <button
          onClick={handleGenerate}
          disabled={loading}
          className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-xs font-semibold px-6 py-2 rounded-lg transition-colors"
        >
          {loading ? "Starting..." : "Generate Video"}
        </button>
      </header>

      <div className="max-w-3xl mx-auto px-6 py-10">
        <h1 className="text-2xl font-bold mb-1">Write your script</h1>
        <p className="text-gray-400 text-sm mb-8">
          Write each section below — label is the rank name (e.g. THE BROKE STUDENT), narration is what the voiceover will say.
        </p>

        {/* Title + Voice */}
        <div className="flex gap-4 mb-8">
          <div className="flex-1">
            <label className="block text-xs text-gray-400 uppercase tracking-widest mb-2">
              Video title
            </label>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Every Type of Student From Broke to CEO"
              className="w-full bg-[#161616] border border-[#2a2a2a] rounded-lg px-4 py-3 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-500"
            />
          </div>
          <div className="w-52">
            <label className="block text-xs text-gray-400 uppercase tracking-widest mb-2">
              Narrator voice
            </label>
            <select
              value={voice}
              onChange={(e) => setVoice(e.target.value)}
              className="w-full bg-[#161616] border border-[#2a2a2a] rounded-lg px-4 py-3 text-sm text-white focus:outline-none focus:border-blue-500"
            >
              {VOICES.map((v) => (
                <option key={v.id} value={v.id}>{v.label}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Sections */}
        <div className="space-y-3 mb-6">
          {sections.map((s, i) => (
            <div key={i} className="bg-[#161616] border border-[#2a2a2a] rounded-xl p-5">
              <div className="flex items-center gap-3 mb-4">
                <span className="w-7 h-7 rounded-full bg-blue-600 text-xs font-bold flex items-center justify-center shrink-0">
                  {s.rank}
                </span>
                <input
                  value={s.label}
                  onChange={(e) => updateSection(i, "label", e.target.value)}
                  placeholder="Section name  (e.g. THE BROKE STUDENT)"
                  className="flex-1 bg-[#0d0d0d] border border-[#2a2a2a] rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-500"
                />
                {sections.length > 1 && (
                  <button
                    onClick={() => removeSection(i)}
                    className="text-gray-600 hover:text-red-400 text-xs transition-colors"
                  >
                    Remove
                  </button>
                )}
              </div>
              <textarea
                value={s.narration}
                onChange={(e) => updateSection(i, "narration", e.target.value)}
                placeholder="Narration — what the voiceover will say for this section..."
                rows={3}
                className="w-full bg-[#0d0d0d] border border-[#2a2a2a] rounded-lg px-3 py-2 text-sm text-gray-200 placeholder-gray-600 focus:outline-none focus:border-blue-500 resize-none"
              />
            </div>
          ))}
        </div>

        <button
          onClick={addSection}
          className="w-full border border-dashed border-[#2a2a2a] hover:border-gray-500 text-gray-500 hover:text-gray-300 py-3 rounded-xl text-sm transition-colors mb-8"
        >
          + Add section
        </button>

        {error && <p className="text-red-400 text-sm mb-4">{error}</p>}

        <button
          onClick={handleGenerate}
          disabled={loading}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-semibold py-3 rounded-lg transition-colors"
        >
          {loading ? "Starting generation..." : "Generate Video"}
        </button>
        <p className="text-xs text-gray-600 text-center mt-3">
          Stickman frames drawn locally · Voiceover by edge-tts · Assembled with ffmpeg
        </p>
      </div>
    </div>
  );
}
