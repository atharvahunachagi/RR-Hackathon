"use client";

import { Activity, ShieldAlert, Zap, TrendingUp, AlertCircle } from "lucide-react";
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  Tooltip, 
  ResponsiveContainer, 
  CartesianGrid 
} from "recharts";

export default function PressureExplorerPage() {
  const tierDistribution = [
    { tier: "Low (<50%)", range: "< 0.01235", deliveries: 102365, pct: "50.9%", description: "Routine match state. High balls remaining or blowout deficit." },
    { tier: "Moderate (50-75%)", range: "0.01235 - 0.02105", deliveries: 48603, pct: "24.2%", description: "Elevating tactical tension. Middle overs with wickets in hand." },
    { tier: "High (Top 25%)", range: "0.02105 - 0.03276", deliveries: 29718, pct: "14.8%", description: "Match inflection points. Close chases, powerplay crises, death finishes." },
    { tier: "Critical (Top 10%)", range: ">= 0.03276", deliveries: 20313, pct: "10.1%", description: "Game-deciding deliveries. Last-over finishes, steep required run rates." },
  ];

  const phaseLeverage = [
    { phase: "Powerplay (1-6)", avgLeverage: 0.0118, closeChaseLeverage: 0.0182 },
    { phase: "Middle (7-15)", avgLeverage: 0.0134, closeChaseLeverage: 0.0215 },
    { phase: "Death (16-20)", avgLeverage: 0.0248, closeChaseLeverage: 0.0396 },
  ];

  return (
    <div className="space-y-8">
      <div className="border-b border-[#1E2C52] pb-6">
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Pressure & Leverage Explorer</h1>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          Uncovering the continuous physics of cricket pressure across overs, phases, and game states.
        </p>
      </div>

      {/* Core Insight Callout */}
      <div className="bg-gradient-to-r from-[#0F1A36] to-[#162347] border border-[#E83A82]/40 rounded-2xl p-6 sm:p-8 space-y-3 shadow-xl">
        <div className="inline-flex items-center space-x-2 text-[#FF5E9E] text-xs font-bold uppercase tracking-wider">
          <Zap className="w-4 h-4" />
          <span>The Core Hackathon Insight</span>
        </div>
        <h2 className="text-xl sm:text-2xl font-black text-white">
          Death Overs &ne; Automatic High Pressure
        </h2>
        <p className="text-xs sm:text-sm text-slate-300 leading-relaxed max-w-4xl">
          Conventional analytics equates pressure purely with overs 16–20. In reality, a blowout where the batting team is 140/2 chasing 150 in over 18 has an Expected Leverage of less than <strong className="text-white">0.005</strong>. 
          Conversely, over 4 of a tight run chase where 3 quick wickets have fallen creates extreme leverage of over <strong className="text-[#FF5E9E]">0.035</strong>. 
          Our system dynamically weights every delivery by its true mathematical win probability swing.
        </p>
      </div>

      {/* Tier Distribution Table */}
      <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl overflow-hidden">
        <div className="p-4 bg-[#0A1128] border-b border-[#1E2C52]">
          <h3 className="text-sm font-bold text-white flex items-center space-x-2">
            <Activity className="w-4 h-4 text-blue-400" />
            <span>Standardized Empirical Leverage Tiers (Frozen on 2022–2024 Dev Data)</span>
          </h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#080D1F] text-slate-400 uppercase text-[11px] border-b border-[#1E2C52]">
              <tr>
                <th className="py-3 px-4 font-bold">Leverage Tier</th>
                <th className="py-3 px-4 font-bold">Expected Leverage (EL) Range</th>
                <th className="py-3 px-4 font-bold text-right">Deliveries</th>
                <th className="py-3 px-4 font-bold text-right">% of Dataset</th>
                <th className="py-3 px-4 font-bold">Operational Context</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1E2C52]/60">
              {tierDistribution.map((t, i) => (
                <tr key={i} className="hover:bg-[#162347]/50">
                  <td className="py-3 px-4 font-bold text-white">{t.tier}</td>
                  <td className="py-3 px-4 font-mono text-slate-300">{t.range}</td>
                  <td className="py-3 px-4 text-right font-mono text-slate-200">{t.deliveries.toLocaleString()}</td>
                  <td className="py-3 px-4 text-right font-mono text-[#FF5E9E] font-bold">{t.pct}</td>
                  <td className="py-3 px-4 text-slate-400">{t.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Phase Comparison Chart */}
      <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-6 space-y-4">
        <div>
          <h3 className="text-base font-bold text-white">Mean Expected Leverage: All Matches vs Close Chases</h3>
          <p className="text-xs text-slate-400">Notice how a close chase amplifies leverage across every single phase</p>
        </div>
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={phaseLeverage} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1E2C52" />
              <XAxis dataKey="phase" stroke="#64748B" fontSize={12} />
              <YAxis stroke="#64748B" fontSize={12} />
              <Tooltip 
                contentStyle={{ backgroundColor: "#0A1128", borderColor: "#1E2C52", borderRadius: "8px", fontSize: "12px" }}
              />
              <Bar dataKey="avgLeverage" fill="#255394" name="Global Average Leverage" radius={[4, 4, 0, 0]} />
              <Bar dataKey="closeChaseLeverage" fill="#E83A82" name="Close Chase Leverage (<= 45 req)" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
