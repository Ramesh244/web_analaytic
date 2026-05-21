"use client";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Widget } from "@/types";
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";

const COLORS = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"];

export default function DashboardChart({ widget, dashboardId }: { widget: Widget; dashboardId: string }) {
  const { data, isLoading, error } = useQuery({
    queryKey: ["widget-data", widget.id],
    queryFn: async () => (await api.get(`/dashboards/${dashboardId}/widgets/${widget.id}/data`)).data,
    refetchInterval: 60_000,
  });

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-5">
      <h3 className="text-sm font-medium text-gray-700 mb-4">{widget.title}</h3>

      {isLoading && <div className="h-32 flex items-center justify-center text-gray-400 text-sm">Loading...</div>}
      {error && <div className="h-32 flex items-center justify-center text-red-400 text-sm">Failed to load</div>}

      {data && widget.widget_type === "kpi" && (
        <div className="text-4xl font-bold text-gray-900">{data.value.toLocaleString()}</div>
      )}

      {data?.data && widget.widget_type === "line" && (
        <ResponsiveContainer width="100%" height={160}>
          <LineChart data={data.data}>
            <XAxis dataKey="date" tick={{ fontSize: 11 }} tickFormatter={d => d.slice(5)} />
            <YAxis tick={{ fontSize: 11 }} />
            <Tooltip />
            <Line type="monotone" dataKey="count" stroke="#3b82f6" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      )}

      {data?.data && widget.widget_type === "bar" && (
        <ResponsiveContainer width="100%" height={160}>
          <BarChart data={data.data}>
            <XAxis dataKey="date" tick={{ fontSize: 11 }} tickFormatter={d => d.slice(5)} />
            <YAxis tick={{ fontSize: 11 }} />
            <Tooltip />
            <Bar dataKey="count" fill="#3b82f6" radius={[3, 3, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}

      {data?.data && widget.widget_type === "pie" && (
        <ResponsiveContainer width="100%" height={160}>
          <PieChart>
            <Pie data={data.data} dataKey="count" nameKey="date" cx="50%" cy="50%" outerRadius={60}>
              {data.data.map((_: unknown, i: number) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}