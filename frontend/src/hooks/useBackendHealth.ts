import { useCallback, useEffect, useRef, useState } from "react";
import { fetchBackendHealth } from "../services/api";
import type { HealthCheckState } from "../types/health";

export function useBackendHealth() {
  const [state, setState] = useState<HealthCheckState>({
    connectionState: "loading",
    data: null,
    error: null,
    lastCheckedAt: null,
  });

  const activeRequestRef = useRef<AbortController | null>(null);

  const checkHealth = useCallback(async () => {
    activeRequestRef.current?.abort();
    const controller = new AbortController();
    activeRequestRef.current = controller;

    setState((prev) => ({
      ...prev,
      connectionState: "loading",
      error: null,
    }));

    try {
      const data = await fetchBackendHealth(controller.signal);
      if (controller.signal.aborted) {
        return;
      }
      setState({
        connectionState: "connected",
        data,
        error: null,
        lastCheckedAt: new Date().toLocaleTimeString(),
      });
    } catch (error) {
      if (error instanceof DOMException && error.name === "AbortError") {
        return;
      }
      const message =
        error instanceof Error ? error.message : "Unexpected error checking backend status.";
      setState({
        connectionState: "error",
        data: null,
        error: message,
        lastCheckedAt: new Date().toLocaleTimeString(),
      });
    }
  }, []);

  useEffect(() => {
    void checkHealth();
    return () => {
      activeRequestRef.current?.abort();
    };
  }, [checkHealth]);

  return {
    ...state,
    refresh: checkHealth,
  };
}
