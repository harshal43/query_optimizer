import { useEffect, useRef, useCallback } from 'react';
import { useDispatch } from 'react-redux';
import { processSSEEvent, resetOptimization } from '../store/optimizationSlice';
import { setIsOptimizing } from '../store/querySlice';
import { SSEEvent } from '../types';

export function useSSE() {
  const dispatch = useDispatch();
  const eventSourceRef = useRef<EventSource | null>(null);

  const startStream = useCallback((
    query: string,
    sessionId: string,
    warehouse: string,
    abTest: boolean,
    llmProvider: string
  ) => {
    // Close existing connection
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }

    dispatch(resetOptimization());
    dispatch(setIsOptimizing(true));

    const params = new URLSearchParams({
      query,
      session_id: sessionId,
      warehouse,
      ab_test: String(abTest),
      llm_provider: llmProvider,
    });

    const es = new EventSource(`/api/v1/queries/optimize/stream?${params.toString()}`);
    eventSourceRef.current = es;

    es.onmessage = (event) => {
      try {
        const data: SSEEvent = JSON.parse(event.data);
        dispatch(processSSEEvent(data));
      } catch (err) {
        console.error('Failed to parse SSE event:', err);
      }
    };

    es.onerror = (err) => {
      console.error('SSE error:', err);
      es.close();
      dispatch(setIsOptimizing(false));
    };

    return es;
  }, [dispatch]);

  const closeStream = useCallback(() => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }
    dispatch(setIsOptimizing(false));
  }, [dispatch]);

  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
    };
  }, []);

  return { startStream, closeStream };
}
