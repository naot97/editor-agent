"use client";

import { useState } from "react";
import { VideoUpload } from "@/components/VideoUpload";
import { Chat } from "@/components/Chat";

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://localhost:8000";

export default function Home() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [filename, setFilename] = useState<string | null>(null);

  return (
    <main className="h-screen flex flex-col">
      <header className="border-b border-neutral-800 px-5 py-3">
        <h1 className="font-semibold">editor-agent</h1>
        <p className="text-xs text-neutral-500">
          {sessionId ? `session ${sessionId} · ${filename}` : "upload clip để bắt đầu"}
        </p>
      </header>

      {!sessionId ? (
        <div className="flex-1 flex items-center justify-center p-8">
          <div className="w-full max-w-md">
            <VideoUpload
              backendUrl={BACKEND_URL}
              onUploaded={(res, previewUrl) => {
                setSessionId(res.session_id);
                setVideoUrl(previewUrl);
                setFilename(res.filename);
              }}
            />
          </div>
        </div>
      ) : (
        <div className="flex-1 grid grid-cols-1 md:grid-cols-[minmax(0,1fr)_420px] overflow-hidden">
          <div className="flex items-center justify-center bg-black p-4 overflow-hidden">
            {videoUrl && (
              <video
                src={videoUrl}
                controls
                className="max-h-full max-w-full rounded-lg shadow-lg"
              />
            )}
          </div>
          <aside className="border-l border-neutral-800 flex flex-col overflow-hidden">
            <Chat sessionId={sessionId} backendUrl={BACKEND_URL} />
          </aside>
        </div>
      )}
    </main>
  );
}
