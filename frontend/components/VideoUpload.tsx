"use client";

import { useState, useRef } from "react";
import type { UploadResponse } from "@/lib/types";

type Props = {
  onUploaded: (res: UploadResponse, previewUrl: string) => void;
  backendUrl: string;
};

export function VideoUpload({ onUploaded, backendUrl }: Props) {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = async (file: File) => {
    setUploading(true);
    setError(null);
    try {
      const fd = new FormData();
      fd.append("file", file);
      const res = await fetch(`${backendUrl}/upload`, { method: "POST", body: fd });
      if (!res.ok) throw new Error(`upload failed: ${res.status}`);
      const data: UploadResponse = await res.json();
      const previewUrl = URL.createObjectURL(file);
      onUploaded(data, previewUrl);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="border-2 border-dashed border-neutral-700 rounded-xl p-8 text-center">
      <input
        ref={inputRef}
        type="file"
        accept="video/*"
        className="hidden"
        onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
      />
      <button
        onClick={() => inputRef.current?.click()}
        disabled={uploading}
        className="px-5 py-3 bg-neutral-800 hover:bg-neutral-700 rounded-lg disabled:opacity-50"
      >
        {uploading ? "Uploading..." : "Upload video"}
      </button>
      <p className="text-sm text-neutral-500 mt-3">MP4 / MOV / WebM — under 100MB</p>
      {error && <p className="text-red-400 mt-2 text-sm">{error}</p>}
    </div>
  );
}
