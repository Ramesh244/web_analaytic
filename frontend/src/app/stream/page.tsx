"use client";
import { useState, useCallback } from "react";
import { useWebSocket } from "@/hooks/useWebSocket";

interface LiveEvent { type: string; data: string; ts: number; }

export default function StreamPage() {
  const [events, setEvents] = useState<LiveEvent[]>([]);
  const [connected, setConnected] = useState(false);

  const onMessage = useCallback((data: unknown) => {
    setEvents(prev => [{ type: "event", data: JSON.stringify(data), ts: Date.now() }, ...prev].slice(0, 200));
  }, []);

  useWebSocket(`${process.env.NEXT_PUBLIC_WS_URL}/ws/stream`, {
    onMessage,
    onConnect: () => setConnected(true),
  });

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-semibold text-gray-900">Live Event Stream</h1>
          <span className={`text-xs px-3 py-1 rounded-full font-medium ${connected ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"}`}>
            {connected ? "● Connected" : "○ Connecting..."}
          </span>
        </div>
        <div className="bg-gray-900 rounded-xl overflow-hidden">
          <div className="p-4 border-b border-gray-800 flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-red-500" />
            <div className="w-3 h-3 rounded-full bg-yellow-500" />
            <div className="w-3 h-3 rounded-full bg-green-500" />
            <span className="text-gray-400 text-xs ml-2 font-mono">event-stream</span>
          </div>
          <div className="p-4 h-96 overflow-y-auto font-mono text-sm space-y-1">
            {events.length === 0 && <p className="text-gray-500">Waiting for events...</p>}
            {events.map((e, i) => (
              <div key={i} className="text-green-400">
                <span className="text-gray-500 mr-3">{new Date(e.ts).toISOString().slice(11, 19)}</span>
                {e.data}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}