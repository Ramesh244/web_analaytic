"use client";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Dashboard } from "@/types";
import { useState } from "react";
import Link from "next/link";

export default function DashboardsPage() {
  const qc = useQueryClient();
  const [name, setName] = useState("");
  const [creating, setCreating] = useState(false);

  const { data: dashboards = [], isLoading } = useQuery<Dashboard[]>({
    queryKey: ["dashboards"],
    queryFn: async () => (await api.get("/dashboards")).data,
  });

  const create = useMutation({
    mutationFn: (n: string) => api.post("/dashboards", { name: n, refresh_interval: 60 }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["dashboards"] }); setName(""); setCreating(false); },
  });

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-5xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-2xl font-semibold text-gray-900">Dashboards</h1>
          <button onClick={() => setCreating(true)}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-700">
            + New dashboard
          </button>
        </div>

        {creating && (
          <div className="bg-white border border-gray-200 rounded-xl p-4 mb-6 flex gap-3">
            <input value={name} onChange={e => setName(e.target.value)} placeholder="Dashboard name"
              className="flex-1 border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
            <button onClick={() => create.mutate(name)} className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm">Create</button>
            <button onClick={() => setCreating(false)} className="text-gray-500 px-3 py-2 text-sm">Cancel</button>
          </div>
        )}

        {isLoading && <p className="text-gray-500">Loading...</p>}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {dashboards.map(d => (
            <Link key={d.id} href={`/dashboard/${d.id}`}
              className="bg-white border border-gray-200 rounded-xl p-5 hover:shadow-md transition-shadow">
              <h3 className="font-medium text-gray-900">{d.name}</h3>
              {d.description && <p className="text-sm text-gray-500 mt-1">{d.description}</p>}
              <div className="flex items-center gap-3 mt-3 text-xs text-gray-400">
                <span>{d.widgets.length} widgets</span>
                {d.is_public && <span className="bg-green-100 text-green-700 px-2 py-0.5 rounded-full">Public</span>}
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}