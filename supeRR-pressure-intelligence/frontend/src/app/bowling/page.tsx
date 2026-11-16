"use client";

import { useState } from "react";
import Link from "next/link";
import { officialBowlers } from "@/lib/data";
import { Search, ChevronRight, Info, ShieldCheck } from "lucide-react";

export default function BowlingPage() {
  const [searchTerm, setSearchTerm] = useState("");
  const [archetypeFilter, setArchetypeFilter] = useState("ALL");

  const bowlers = officialBowlers.rankings;

  const filtered = bowlers.filter((b: any) => {
    const matchName = b.player_name.toLowerCase().includes(searchTerm.toLowerCase()) || 
                      b.player_id.toString().includes(searchTerm);
    const matchArch = archetypeFilter === "ALL" || b.primary_archetype === archetypeFilter;
    return matchName && matchArch;
  });

  const archetypes = ["ALL", ...Array.from(new Set(bowlers.map((b: any) => b.primary_archetype)))];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-[#1E2C52] pb-6">
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Bowling Intelligence</h1>
            <span className="px-2.5 py-0.5 rounded text-xs font-bold bg-blue-500/20 text-blue-300 border border-blue-500/30">
              Official Top 10
            </span>
          </div>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Empirical-Bayes partial pooling across high-leverage deliveries (Top 25% Expected Leverage, EL &ge; 0.02105).
          </p>
        </div>

        {/* Search & Filter */}
        <div className="flex items-center gap-3">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input 
              type="text"
              placeholder="Search bowler or ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-9 pr-4 py-1.5 text-xs rounded-lg bg-[#0F1A36] border border-[#1E2C52] text-white focus:outline-none focus:border-blue-400 w-48 sm:w-60"
            />
          </div>
          <select 
            value={archetypeFilter}
            onChange={(e) => setArchetypeFilter(e.target.value)}
            className="px-3 py-1.5 text-xs rounded-lg bg-[#0F1A36] border border-[#1E2C52] text-white focus:outline-none focus:border-blue-400"
          >
            {archetypes.map((a: any) => (
              <option key={a} value={a}>{a}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Methodology Callout: Score Direction Clarity */}
      <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-4 flex items-start space-x-3 text-xs text-slate-300">
        <ShieldCheck className="w-5 h-5 text-emerald-400 flex-shrink-0 mt-0.5" />
        <div>
          <strong className="text-white">Understanding Bowling Score Direction:</strong> 
          <span className="ml-1 text-slate-300">
            In our mathematical formulation, bowling residual is: 
            <code className="text-blue-300 mx-1">-(actual_runs - expected_runs) + 0.5 * dot_residual + 3.0 * wicket_residual</code>. 
            Because typical T20 delivery expectation is positive (~1.27 runs), the baseline expectation creates a negative shift centered around &mu;<sub>0</sub> = -1.2756. 
            <strong> Values closer to zero (higher algebraically, e.g. -1.19 &gt; -1.27) represent superior run suppression and wicket taking above context!</strong>
          </span>
        </div>
      </div>

      {/* Official Table */}
      <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#0A1128] text-slate-400 uppercase tracking-wider text-[11px] border-b border-[#1E2C52]">
              <tr>
                <th className="py-3.5 px-4 font-bold text-center w-12">Rank</th>
                <th className="py-3.5 px-4 font-bold">Player Name</th>
                <th className="py-3.5 px-4 font-bold text-right">Posterior Mean</th>
                <th className="py-3.5 px-4 font-bold text-center">90% Credible Interval</th>
                <th className="py-3.5 px-4 font-bold text-right">P(Top 10)</th>
                <th className="py-3.5 px-4 font-bold text-right">Clutch Delta</th>
                <th className="py-3.5 px-4 font-bold text-center">Pressure Balls</th>
                <th className="py-3.5 px-4 font-bold text-center">Reliability</th>
                <th className="py-3.5 px-4 font-bold">Archetype</th>
                <th className="py-3.5 px-4 text-center">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1E2C52]/60">
              {filtered.map((b: any) => (
                <tr key={b.player_id} className="hover:bg-[#162347]/60 transition-colors">
                  <td className="py-3 px-4 text-center">
                    <span className={`inline-flex items-center justify-center w-6 h-6 rounded-full font-bold ${
                      b.official_rank === 1 ? 'bg-amber-400 text-slate-950 shadow-md shadow-amber-400/20' :
                      b.official_rank === 2 ? 'bg-slate-300 text-slate-950' :
                      b.official_rank === 3 ? 'bg-amber-700 text-white' :
                      'text-slate-400 bg-[#080D1F]'
                    }`}>
                      {b.official_rank}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    <Link href={`/players?id=${b.player_id}`} className="font-extrabold text-white hover:text-blue-300 transition-colors block">
                      {b.player_name}
                    </Link>
                    <span className="text-[10px] text-slate-400 font-mono">ID: {b.player_id}</span>
                  </td>
                  <td className="py-3 px-4 text-right font-mono font-bold text-blue-400 text-sm">
                    {b.posterior_mean.toFixed(4)}
                  </td>
                  <td className="py-3 px-4 text-center font-mono text-slate-300">
                    [{b.credible_interval_90[0]}, {b.credible_interval_90[1]}]
                  </td>
                  <td className="py-3 px-4 text-right">
                    <span className="inline-block px-2 py-0.5 rounded font-mono font-bold bg-blue-500/10 text-blue-300 border border-blue-500/20">
                      {(b.probability_top_10 * 100).toFixed(1)}%
                    </span>
                  </td>
                  <td className="py-3 px-4 text-right font-mono">
                    <span className={b.clutch_delta >= 0 ? "text-emerald-400" : "text-slate-400"}>
                      {b.clutch_delta >= 0 ? `+${b.clutch_delta.toFixed(4)}` : b.clutch_delta.toFixed(4)}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-center font-mono text-slate-300">
                    {b.pressure_balls}
                  </td>
                  <td className="py-3 px-4 text-center">
                    <span className="text-emerald-400 font-bold">{b.reliability_score}</span>
                    <span className="block text-[10px] text-slate-400">{b.confidence_tier}</span>
                  </td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-[#080D1F] text-blue-200 border border-[#1E2C52]">
                      {b.primary_archetype}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-center">
                    <Link href={`/players?id=${b.player_id}`} className="inline-flex items-center text-xs text-slate-400 hover:text-white transition-colors">
                      <ChevronRight className="w-4 h-4" />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
