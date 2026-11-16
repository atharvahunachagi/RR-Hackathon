"use client";

import { useState } from "react";
import { rrAuction } from "@/lib/data";
import { 
  ShoppingBag, 
  Target, 
  Users, 
  Sparkles, 
  ShieldAlert, 
  Zap, 
  DollarSign, 
  Shuffle, 
  Layers, 
  Info,
  CheckCircle2,
  XCircle
} from "lucide-react";

export default function RRAuctionPage() {
  const [activeTab, setActiveTab] = useState<string>("recommendations");
  const [selectedCategory, setSelectedCategory] = useState<string>("Pace-bowling death specialist");

  // Counterfactual Squad Builder State
  const defaultRetained = rrAuction.auction_config.retained_players;
  const [squad, setSquad] = useState<any[]>(defaultRetained);
  const [spentPurse, setSpentPurse] = useState<number>(rrAuction.auction_config.retained_spend_cr);

  const totalPurse = rrAuction.auction_config.total_purse_cr;
  const remainingPurse = totalPurse - spentPurse;

  const recsMap = rrAuction.recruitment_recommendations as Record<string, any>;
  const categories = Object.keys(recsMap);
  const currentRecommendations = recsMap[selectedCategory] || [];

  const handleAddPlayer = (player: any, estCost: number = 5.0) => {
    if (squad.some(p => p.player_id === player.player_id)) return;
    if (spentPurse + estCost > totalPurse) {
      alert("Purse exceeded! Cannot add player.");
      return;
    }
    setSquad([...squad, {
      player_id: player.player_id,
      player_name: player.player_name,
      role: player.role,
      price_cr: estCost,
      overseas: player.role.includes("Overseas"),
      category: selectedCategory
    }]);
    setSpentPurse(prev => prev + estCost);
  };

  const handleRemovePlayer = (playerId: number, cost: number) => {
    setSquad(squad.filter(p => p.player_id !== playerId));
    setSpentPurse(prev => Math.max(0, prev - cost));
  };

  return (
    <div className="space-y-8">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-[#0F1A36] via-[#1E2C52] to-[#0A1128] border border-[#E83A82]/50 rounded-2xl p-6 sm:p-8 space-y-3 relative overflow-hidden shadow-2xl">
        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-[#E83A82]/20 border border-[#E83A82]/40 text-[#FF5E9E] text-xs font-bold uppercase tracking-wider">
          <ShoppingBag className="w-3.5 h-3.5" />
          <span>Rajasthan Royals IPL 2027 Recruitment Intelligence</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-black text-white">
          RR Strategic Auction & Recruitment Engine
        </h1>
        <p className="text-xs sm:text-sm text-slate-300 max-w-3xl leading-relaxed">
          Driven by the <strong className="text-[#FF5E9E]">RR Pressure Fit Score (RRPFS)</strong>. 
          Engineered to systematically solve historical franchise vulnerabilities: death bowling run leakage (10.70 RPO), 
          middle-overs spin penetration, and death wicket preservation.
        </p>
      </div>

      {/* Navigation Tabs */}
      <div className="flex border-b border-[#1E2C52] space-x-2 overflow-x-auto pb-1">
        {[
          { id: "recommendations", label: "Role Recommendations (RRPFS)", icon: Target },
          { id: "specialists", label: "Pressure Specialists", icon: Zap },
          { id: "hidden_value", label: "Hidden Value Finder", icon: Sparkles },
          { id: "substitutions", label: "Role Substitutions", icon: Shuffle },
          { id: "compatibility", label: "Pressure Compatibility Matrix", icon: Layers },
          { id: "simulator", label: "Counterfactual Squad Builder", icon: Users },
        ].map(tab => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-2 px-4 py-2.5 rounded-t-lg text-xs font-bold transition-all whitespace-nowrap ${
                isActive 
                  ? "bg-[#0F1A36] text-[#FF5E9E] border-t-2 border-l border-r border-[#E83A82] border-b-transparent" 
                  : "text-slate-400 hover:text-white"
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* TAB 1: Recommendations */}
      {activeTab === "recommendations" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-bold text-white">Select Recruitment Target Category</h2>
              <p className="text-xs text-slate-400">Scored via multi-component RRPFS metric</p>
            </div>
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="px-4 py-2 text-xs rounded-lg bg-[#0F1A36] border border-[#1E2C52] text-white focus:outline-none focus:border-[#E83A82] max-w-xs"
            >
              {categories.map(cat => (
                <option key={cat} value={cat}>{cat}</option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {currentRecommendations.map((cand: any, i: number) => (
              <div key={i} className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-5 space-y-4 hover:border-[#E83A82]/50 transition-all">
                <div className="flex items-start justify-between">
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="text-xs font-mono font-bold text-slate-400">#{i + 1}</span>
                      <h3 className="text-lg font-black text-white">{cand.player_name}</h3>
                      <span className="px-2 py-0.5 rounded text-[10px] bg-[#080D1F] text-slate-300 font-mono">
                        ID: {cand.player_id}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 mt-1">
                      Archetype: <span className="text-amber-300 font-semibold">{cand.primary_archetype}</span> • 
                      Reliability: <span className="text-emerald-400 font-bold">{cand.reliability_score}</span>
                    </p>
                  </div>
                  <div className="bg-[#080D1F] border border-[#1E2C52] rounded-lg px-3 py-1.5 text-center">
                    <span className="text-[10px] uppercase tracking-wider text-slate-400 block font-semibold">RRPFS</span>
                    <span className="text-lg font-black text-[#FF5E9E]">{cand.rrpfs_score}</span>
                  </div>
                </div>

                <div className="bg-[#080D1F] rounded-lg p-3 text-xs space-y-1 border border-[#1E2C52]/50">
                  <p className="text-slate-300"><strong className="text-white">Rationale:</strong> {cand.recruitment_rationale}</p>
                  <p className="text-slate-400 text-[11px]"><strong className="text-slate-300">Uncertainty:</strong> {cand.risks_and_uncertainty}</p>
                </div>

                <div className="flex items-center justify-between text-xs pt-1">
                  <span className="text-slate-400 font-mono">
                    PostMean: <strong className="text-white">{cand.posterior_mean}</strong> (CI: [{cand.credible_interval_90[0]}, {cand.credible_interval_90[1]}])
                  </span>
                  <button
                    onClick={() => handleAddPlayer(cand, 6.0)}
                    className="px-3 py-1 rounded bg-[#E83A82]/20 hover:bg-[#E83A82] text-[#FF5E9E] hover:text-white border border-[#E83A82]/40 text-xs font-bold transition-all"
                  >
                    + Add to Squad
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 2: Pressure Specialists */}
      {activeTab === "specialists" && (
        <div className="space-y-4">
          <div className="border-b border-[#1E2C52] pb-3">
            <h2 className="text-base font-bold text-white">Pressure Specialists (Highest Clutch Delta)</h2>
            <p className="text-xs text-slate-400">Players who elevate significantly above their normal baseline when leverage spikes</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {rrAuction.pressure_specialists.map((p: any, i: number) => (
              <div key={i} className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-4 space-y-2">
                <div className="flex items-center justify-between">
                  <h3 className="font-extrabold text-white text-sm">{p.player_name}</h3>
                  <span className="text-xs font-mono font-bold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                    +{p.clutch_delta}
                  </span>
                </div>
                <p className="text-xs text-slate-400 font-mono">Role: {p.role} • Reliability: {p.reliability_score}</p>
                <p className="text-[11px] text-slate-300 bg-[#080D1F] p-2 rounded border border-[#1E2C52]">{p.specialist_insight}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 3: Hidden Value */}
      {activeTab === "hidden_value" && (
        <div className="space-y-4">
          <div className="border-b border-[#1E2C52] pb-3">
            <h2 className="text-base font-bold text-white">Hidden Value Finder</h2>
            <p className="text-xs text-slate-400">High reliability & execution under leverage without commanding marquee auction premiums</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {rrAuction.hidden_value_candidates.map((p: any, i: number) => (
              <div key={i} className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-4 space-y-2">
                <div className="flex items-center justify-between">
                  <h3 className="font-extrabold text-white text-sm">{p.player_name}</h3>
                  <span className="text-xs font-mono font-bold text-amber-300 bg-amber-500/10 px-2 py-0.5 rounded border border-amber-500/20">
                    Rel: {p.reliability_score}
                  </span>
                </div>
                <p className="text-xs text-slate-400 font-mono">Role: {p.role} • Pressure Balls: {p.pressure_balls}</p>
                <p className="text-[11px] text-slate-300 bg-[#080D1F] p-2 rounded border border-[#1E2C52]">{p.hidden_value_insight}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 4: Substitutions */}
      {activeTab === "substitutions" && (
        <div className="space-y-6">
          <div className="border-b border-[#1E2C52] pb-3">
            <h2 className="text-base font-bold text-white">Role Substitution Engine</h2>
            <p className="text-xs text-slate-400">Statistical alternatives if marquee targets are unavailable or retained</p>
          </div>
          <div className="space-y-6">
            {Object.entries(rrAuction.role_substitutions).map(([target, subs]: [string, any]) => (
              <div key={target} className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-5 space-y-3">
                <h3 className="text-sm font-black text-[#FF5E9E] uppercase tracking-wide">Target: {target}</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                  {subs.map((s: any, idx: number) => (
                    <div key={idx} className="bg-[#080D1F] border border-[#1E2C52] rounded-lg p-3 space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-white text-xs">{s.substitute_name}</span>
                        <span className="text-[11px] font-mono text-emerald-400 font-bold">{s.similarity_score}% match</span>
                      </div>
                      <p className="text-[11px] text-slate-300">{s.rationale}</p>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 5: Compatibility */}
      {activeTab === "compatibility" && (
        <div className="space-y-4">
          <div className="border-b border-[#1E2C52] pb-3">
            <h2 className="text-base font-bold text-white">Pressure Compatibility Matrix</h2>
            <p className="text-xs text-slate-400">Complementary combinations that maximize tactical synergy under pressure</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {rrAuction.compatibility_matrix.map((c: any, i: number) => (
              <div key={i} className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-5 space-y-2">
                <div className="flex items-center justify-between">
                  <h3 className="font-extrabold text-white text-sm">{c.combination}</h3>
                  <span className="text-xs font-mono font-bold text-[#FF5E9E] bg-pink-500/10 px-2 py-0.5 rounded border border-pink-500/20">
                    {c.compatibility_score}% Synergy
                  </span>
                </div>
                <span className="text-[10px] text-amber-400 uppercase font-bold tracking-wider block">{c.synergy_type}</span>
                <p className="text-xs text-slate-300 bg-[#080D1F] p-3 rounded-lg border border-[#1E2C52]">{c.tactical_impact}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 6: Counterfactual Squad Simulator */}
      {activeTab === "simulator" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-4 text-center">
              <span className="text-xs text-slate-400 uppercase font-semibold">Total Purse Limit</span>
              <span className="text-2xl font-black text-white block mt-1">₹{totalPurse} Cr</span>
              <span className="text-[10px] text-slate-400">Official BCCI IPL 2025 Guidelines</span>
            </div>
            <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-4 text-center">
              <span className="text-xs text-slate-400 uppercase font-semibold">Allocated / Spent</span>
              <span className="text-2xl font-black text-[#FF5E9E] block mt-1">₹{spentPurse.toFixed(1)} Cr</span>
              <span className="text-[10px] text-slate-400">{squad.length} / 25 Squad Slots</span>
            </div>
            <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-4 text-center">
              <span className="text-xs text-slate-400 uppercase font-semibold">Remaining Purse</span>
              <span className={`text-2xl font-black block mt-1 ${remainingPurse >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                ₹{remainingPurse.toFixed(1)} Cr
              </span>
              <span className="text-[10px] text-slate-400">Available for Bidding</span>
            </div>
          </div>

          <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl overflow-hidden">
            <div className="p-4 bg-[#0A1128] border-b border-[#1E2C52] flex items-center justify-between">
              <h3 className="text-sm font-bold text-white">Current Hypothetical Squad ({squad.length} Players)</h3>
              <span className="text-[11px] text-slate-400">Interactive Simulation</span>
            </div>
            <div className="divide-y divide-[#1E2C52]/60 max-h-96 overflow-y-auto">
              {squad.map((p: any) => (
                <div key={p.player_id} className="p-3 px-4 flex items-center justify-between text-xs hover:bg-[#162347]/40">
                  <div className="flex items-center space-x-3">
                    <span className="font-bold text-white">{p.player_name}</span>
                    <span className="text-slate-400 text-[11px]">({p.role})</span>
                    <span className="text-[10px] px-2 py-0.5 rounded bg-[#080D1F] text-amber-300 border border-[#1E2C52]">{p.category}</span>
                  </div>
                  <div className="flex items-center space-x-4">
                    <span className="font-mono font-bold text-emerald-400">₹{p.price_cr} Cr</span>
                    {p.category !== "Retained Core" && (
                      <button
                        onClick={() => handleRemovePlayer(p.player_id, p.price_cr)}
                        className="text-red-400 hover:text-red-300 font-bold"
                      >
                        Remove
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
