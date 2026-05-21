"use client";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Dashboard } from "@/types";
import { useWebSocket } from "@/hooks/useWebSocket";
import { useState, useCallback } from "react";
import DashboardChart from "@/components/charts/DashboardChart";

export default function DashboardPage({ params }: { params: { id: string } }) {
  const [liveCount, setLiveCount] = useState(0);

  const { data: dashboard, isLoading } = useQuery<Dashboard>({
    queryKey: ["dashboard", params.id],
    queryFn: async () => (await api.get(`/dashboards/${params.id}`)).data,
  });

  useWebSocket(
    `${process.env.NEXT_PUBLIC_WS_URL}/ws/${params.id}`,
    { onMessage: useCallback(() => setLiveCount(c => c + 1), []) }
  );

  if (isLoading) return <div className="p-8 text-gray-500">Loading dashboard...</div>;
  if (!dashboard) return <div className="p-8 text-red-500">Dashboard not found</div>;

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-semibold text-gray-900">{dashboard.name}</h1>
            {dashboard.description && <p className="text-gray-500 text-sm mt-1">{dashboard.description}</p>}
          </div>
          <div className="flex items-center gap-3">
            <span className="text-xs text-gray-400">Live events: {liveCount}</span>
            <a href="/dashboard" className="text-sm text-gray-500 hover:text-gray-700">← Back</a>
          </div>
        </div>

        {dashboard.widgets.length === 0 && (
          <div className="bg-white border border-dashed border-gray-300 rounded-xl p-12 text-center">
            <p className="text-gray-500">No widgets yet. Add one to get started.</p>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {dashboard.widgets.map(widget => (
            <DashboardChart key={widget.id} widget={widget} dashboardId={params.id} />
          ))}
        </div>
      </div>
    </div>
  );
}