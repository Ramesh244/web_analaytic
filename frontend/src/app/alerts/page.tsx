"use client";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { AlertRule } from "@/types";
import { useState } from "react";

const STATUS_COLORS: Record<string, string> = {
  active: "bg-blue-100 text-blue-700",
  triggered: "bg-red-100 text-red-700",
  resolved: "bg-green-100 text-green-700",
  muted: "bg-gray-100 text-gray-700",
};

export default function AlertsPage() {
  const qc = useQueryClient();
  const [form, setForm] = useState({ name: "", metric: "event_count", operator: "gt", threshold: 100, duration_minutes: 5 });
  const [creating, setCreating] = useState(false);

  const { data: alerts = [], isLoading } = useQuery<AlertRule[]>({
    queryKey: ["alerts"],
    queryFn: async () => (await api.get("/alerts")).data,
  });

  const create = useMutation({
    mutationFn: () => api.post("/alerts", form),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["alerts"] }); setCreating(false); },
  });

  const remove = useMutation({
    mutationFn: (id: string) => api.delete(`/alerts/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alerts"] }),
  });

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-2xl font-semibold text-gray-900">Alert Rules</h1>
          <button onClick={() => setCreating(true)} className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-700">+ New alert</button>
        </div>

        {creating && (
          <div className="bg-white border border-gray-200 rounded-xl p-5 mb-6 space-y-3">
            <h3 className="font-medium text-gray-900">New alert rule</h3>
            <input placeholder="Alert name" value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" />
            <div className="flex gap-3">
              <input placeholder="Metric" value={form.metric} onChange={e => setForm(f => ({ ...f, metric: e.target.value }))}
                className="flex-1 border border-gray-300 rounded-lg px-3 py-2 text-sm" />
              <select value={form.operator} onChange={e => setForm(f => ({ ...f, operator: e.target.value }))}
                className="border border-gray-300 rounded-lg px-3 py-2 text-sm">
                <option value="gt">{">"}</option>
                <option value="lt">{"<"}</option>
                <option value="eq">=</option>
              </select>
              <input type="number" placeholder="Threshold" value={form.threshold} onChange={e => setForm(f => ({ ...f, threshold: Number(e.target.value) }))}
                className="w-28 border border-gray-300 rounded-lg px-3 py-2 text-sm" />
            </div>
            <div className="flex gap-3">
              <button onClick={() => create.mutate()} className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm">Create</button>
              <button onClick={() => setCreating(false)} className="text-gray-500 text-sm px-3 py-2">Cancel</button>
            </div>
          </div>
        )}

        {isLoading && <p className="text-gray-500">Loading...</p>}

        <div className="space-y-3">
          {alerts.map(a => (
            <div key={a.id} className="bg-white border border-gray-200 rounded-xl p-5 flex items-center justify-between">
              <div>
                <div className="flex items-center gap-3">
                  <h3 className="font-medium text-gray-900">{a.name}</h3>
                  <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${STATUS_COLORS[a.status]}`}>{a.status}</span>
                </div>
                <p className="text-sm text-gray-500 mt-1">{a.metric} {a.operator} {a.threshold} for {a.duration_minutes}m</p>
              </div>
              <button onClick={() => remove.mutate(a.id)} className="text-red-400 hover:text-red-600 text-sm">Delete</button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}