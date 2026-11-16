"use client";

import { useState, useEffect, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { playerProfiles } from "@/lib/data";
import { 
  UserCheck, 
  Search, 
  Award, 
  ShieldCheck, 
  TrendingUp, 
  Layers, 
  ChevronRight,
  Activity
} from "lucide-react";
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  Tooltip, 
  ResponsiveContainer, 
  CartesianGrid, 
  ReferenceLine 
} from "recharts";

function PlayerProfileContent() {
  const searchParams = useSearchParams();
  const initialId = searchParams.get("id") || "6829"; // Abhishek Sharma default

  const profilesMap = playerProfiles as Record<string, any>;
  const profileKeys = Object.keys(profilesMap);

  const [selectedKey, setSelectedKey] = useState<string>(() => {
    const found = profileKeys.find(k => k.startsWith(initialId + "_"));
    return found || profileKeys[0] || "";
  });

  const [search, setSearch] = useState("");

  const currentProfile = profilesMap[selectedKey];

  // Prepare chart data from tier_performance
  const chartData = currentProfile?.tier_performance ? [
    { name: "Low (<50%)", residual: currentProfile.tier_performance["Low Pressure (<50%)"] || 0 },
    { name: "Moderate (50-75%)", residual: currentProfile.tier_performance["Moderate Pressure (50-75%)"] || 0 },
    { name: "High (Top 25%)", residual: currentProfile.tier_performance["High Pressure (Top 25%)"] || 0 },
    { name: "Critical (Top 10%)", residual: currentProfile.tier_performance["Critical Pressure (Top 10%)"] || 0 },
  ] : [];

  const filteredKeys = profileKeys.filter(k => {
    const p = profilesMap[k];
    return p.player_name.toLowerCase().includes(search.toLowerCase()) || 
           p.player_id.toString().includes(search);
  }).slice(0, 20);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#1E2C52] pb-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Player Dossier & Pressure Profile</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Complete empirical performance breakdown across 4 leverage tiers with match-level uncertainty.
          </p>
        </div>

        {/* Player Switcher */}
        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input 
            type="text"
            placeholder="Type player name or ID..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2 text-xs rounded-lg bg-[#0F1A36] border border-[#1E2C52] text-white focus:outline-none focus:border-[#E83A82]"
          />
          {search && (
            <div className="absolute top-full mt-1 w-full bg-[#0A1128] border border-[#1E2C52] rounded-lg shadow-2xl max-h-60 overflow-y-auto z-50">
              {filteredKeys.map(k => {
                const p = profilesMap[k];
                return (
                  <button
                    key={k}
                    onClick={() => { setSelectedKey(k); setSearch(""); }}
                    className="w-full text-left px-3 py-2 text-xs hover:bg-[#1E2C52] flex items-center justify-between text-slate-200"
                  >
                    <span>{p.player_name} ({p.role})</span>
                    <span className="text-[10px] text-slate-400 font-mono">ID: {p.player_id}</span>
                  </button>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {currentProfile && (
        <div className="space-y-6">
          {/* Header Card */}
          <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-2xl p-6 sm:p-8 relative overflow-hidden">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <span className={`px-2.5 py-0.5 rounded text-[11px] font-bold ${
                    currentProfile.role === 'Batter' ? 'bg-[#E83A82]/20 text-[#FF5E9E] border border-[#E83A82]/30' : 'bg-blue-500/20 text-blue-300 border border-blue-500/30'
                  }`}>
                    {currentProfile.role}
                  </span>
                  <span className="px-2.5 py-0.5 rounded text-[11px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">
                    {currentProfile.primary_archetype}
                  </span>
                  <span className="px-2 py-0.5 rounded text-[10px] bg-[#080D1F] text-slate-400 font-mono border border-[#1E2C52]">
                    ID: {currentProfile.player_id}
                  </span>
                </div>
                <h2 className="text-3xl sm:text-4xl font-black text-white">{currentProfile.player_name}</h2>
                <p className="text-xs text-slate-400">
                  Reliability Classification: <strong className="text-emerald-400">{currentProfile.confidence_tier}</strong> • 
                  Pressure Response: <strong className="text-amber-400">{currentProfile.pressure_classification}</strong>
                </p>
              </div>

              <div className="flex items-center gap-4">
                <div className="bg-[#080D1F] border border-[#1E2C52] rounded-xl p-4 text-center min-w-[110px]">
                  <span className="text-[10px] uppercase tracking-wider text-slate-400 block font-semibold">Posterior Mean</span>
                  <span className={`text-xl font-black ${currentProfile.role === 'Batter' ? 'text-[#FF5E9E]' : 'text-blue-400'}`}>
                    {currentProfile.role === 'Batter' ? `+${currentProfile.posterior_mean}` : currentProfile.posterior_mean}
                  </span>
                </div>
                <div className="bg-[#080D1F] border border-[#1E2C52] rounded-xl p-4 text-center min-w-[110px]">
                  <span className="text-[10px] uppercase tracking-wider text-slate-400 block font-semibold">P(Top 10)</span>
                  <span className="text-xl font-black text-amber-400">
                    {(currentProfile.p_top10 * 100).toFixed(1)}%
                  </span>
                </div>
              </div>
            </div>

            {/* Metrics Ribbon */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-6 pt-6 border-t border-[#1E2C52]">
              <div className="bg-[#0A1128] p-3 rounded-lg border border-[#1E2C52]/60">
                <span className="text-[10px] text-slate-400 block uppercase">90% Credible Interval</span>
                <span className="text-xs font-mono font-bold text-white">[{currentProfile.ci_90[0]}, {currentProfile.ci_90[1]}]</span>
              </div>
              <div className="bg-[#0A1128] p-3 rounded-lg border border-[#1E2C52]/60">
                <span className="text-[10px] text-slate-400 block uppercase">Clutch Delta</span>
                <span className={`text-xs font-mono font-bold ${currentProfile.clutch_delta >= 0 ? 'text-emerald-400' : 'text-slate-300'}`}>
                  {currentProfile.clutch_delta >= 0 ? `+${currentProfile.clutch_delta}` : currentProfile.clutch_delta}
                </span>
              </div>
              <div className="bg-[#0A1128] p-3 rounded-lg border border-[#1E2C52]/60">
                <span className="text-[10px] text-slate-400 block uppercase">Pressure Experience</span>
                <span className="text-xs font-bold text-white">{currentProfile.pressure_deliveries} balls ({currentProfile.pressure_matches} matches)</span>
              </div>
              <div className="bg-[#0A1128] p-3 rounded-lg border border-[#1E2C52]/60">
                <span className="text-[10px] text-slate-400 block uppercase">Consensus Rank</span>
                <span className="text-xs font-bold text-amber-400">#{currentProfile.consensus_rank || "N/A"}</span>
              </div>
            </div>
          </div>

          {/* Pressure Response Curve Chart */}
          <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-2xl p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-base font-bold text-white flex items-center space-x-2">
                  <Activity className="w-4 h-4 text-[#FF5E9E]" />
                  <span>Personal Pressure Response Curve</span>
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">Empirical residual performance across the four leverage quartiles</p>
              </div>
            </div>

            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E2C52" />
                  <XAxis dataKey="name" stroke="#64748B" fontSize={11} />
                  <YAxis stroke="#64748B" fontSize={11} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: "#0A1128", borderColor: "#1E2C52", borderRadius: "8px", fontSize: "12px" }}
                  />
                  <ReferenceLine y={0} stroke="#475569" strokeDasharray="2 2" />
                  <Line 
                    type="monotone" 
                    dataKey="residual" 
                    stroke={currentProfile.role === 'Batter' ? "#E83A82" : "#3B76C4"} 
                    strokeWidth={3} 
                    dot={{ fill: currentProfile.role === 'Batter' ? "#E83A82" : "#3B76C4", r: 5 }} 
                    activeDot={{ r: 7 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function PlayerProfilePage() {
  return (
    <Suspense fallback={<div className="text-slate-400 text-xs">Loading player dossier...</div>}>
      <PlayerProfileContent />
    </Suspense>
  );
}
