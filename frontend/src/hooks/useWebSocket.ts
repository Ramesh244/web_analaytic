import { useEffect, useRef, useCallback } from "react";

interface Options {
  onMessage: (data: unknown) => void;
  onConnect?: () => void;
  reconnectDelay?: number;
}

export function useWebSocket(url: string, options: Options) {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout>>();

  const connect = useCallback(() => {
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => options.onConnect?.();
    ws.onmessage = (e) => {
      try { options.onMessage(JSON.parse(e.data)); } catch {}
    };
    ws.onclose = () => {
      reconnectTimer.current = setTimeout(connect, options.reconnectDelay ?? 3000);
    };
  }, [url]);

  useEffect(() => {
    connect();
    return () => {
      wsRef.current?.close();
      clearTimeout(reconnectTimer.current);
    };
  }, [connect]);
}