"use client";

import { useEffect, useState } from "react";
import { api, type Engagement, type Organization } from "@/lib/api";

const PHASE_LABELS: Record<string, string> = {
  ignite: "Ignite",
  navigate: "Navigate",
  architect: "Architect",
  accelerate: "Accelerate",
  codify: "Codify",
};

const STATUS_COLORS: Record<string, string> = {
  draft: "bg-gray-100 text-gray-700",
  active: "bg-blue-100 text-blue-700",
  paused: "bg-yellow-100 text-yellow-700",
  completed: "bg-green-100 text-green-700",
};

export default function Home() {
  const [health, setHealth] = useState<{ status: string; version: string } | null>(null);
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [engagements, setEngagements] = useState<Engagement[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadData() {
      try {
        const [healthData, orgsData, engData] = await Promise.all([
          api.getHealth(),
          api.listOrganizations(),
          api.listEngagements(),
        ]);
        setHealth(healthData);
        setOrganizations(orgsData);
        setEngagements(engData);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load data");
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center">
        <div className="text-gray-500">Loading...</div>
      </main>
    );
  }

  return (
    <main className="min-h-screen p-8">
      <header className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Mastermind</h1>
        <p className="text-gray-500 mt-1">AI-powered consulting automation platform</p>
        {health && (
          <p className="text-sm text-green-600 mt-2">
            API Status: {health.status} (v{health.version})
          </p>
        )}
        {error && (
          <p className="text-sm text-red-600 mt-2">Error: {error}</p>
        )}
      </header>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="card">
          <h3 className="text-sm font-medium text-gray-500">Organizations</h3>
          <p className="text-3xl font-bold text-gray-900 mt-2">{organizations.length}</p>
        </div>
        <div className="card">
          <h3 className="text-sm font-medium text-gray-500">Active Engagements</h3>
          <p className="text-3xl font-bold text-gray-900 mt-2">
            {engagements.filter((e) => e.status === "active").length}
          </p>
        </div>
        <div className="card">
          <h3 className="text-sm font-medium text-gray-500">Total AI Runs</h3>
          <p className="text-3xl font-bold text-gray-900 mt-2">
            {engagements.reduce((sum, e) => sum + e.total_ai_runs, 0)}
          </p>
        </div>
      </div>

      <section className="mb-8">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Engagements</h2>
        {engagements.length === 0 ? (
          <div className="card text-center text-gray-500">
            No engagements yet. Create your first engagement to get started.
          </div>
        ) : (
          <div className="space-y-4">
            {engagements.map((engagement) => (
              <div key={engagement.id} className="card flex items-center justify-between">
                <div>
                  <h3 className="font-medium text-gray-900">{engagement.name}</h3>
                  <p className="text-sm text-gray-500">
                    {organizations.find((o) => o.id === engagement.organization_id)?.name}
                  </p>
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-sm text-gray-500">
                    Phase: {PHASE_LABELS[engagement.current_phase] || engagement.current_phase}
                  </span>
                  <span
                    className={`px-3 py-1 rounded-full text-sm font-medium ${
                      STATUS_COLORS[engagement.status] || STATUS_COLORS.draft
                    }`}
                  >
                    {engagement.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      <section>
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Organizations</h2>
        {organizations.length === 0 ? (
          <div className="card text-center text-gray-500">
            No organizations yet.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {organizations.map((org) => (
              <div key={org.id} className="card">
                <h3 className="font-medium text-gray-900">{org.name}</h3>
                <p className="text-sm text-gray-500">{org.industry || "No industry"}</p>
              </div>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
