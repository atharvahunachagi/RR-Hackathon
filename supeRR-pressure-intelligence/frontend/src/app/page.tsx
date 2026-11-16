"use client";

import Link from "next/link";
import { officialBatters, officialBowlers, rankingMetadata, rrAuction } from "@/lib/data";
import { 
  Flame, 
  TrendingUp, 
  ShieldCheck, 
  Target, 
  Award, 
  ArrowRight, 
  Sparkles,
  Zap,
  ChevronRight
} from "lucide-react";

export default function ExecutiveDashboard() {
  const topBatter = officialBatters.rankings[0];
  const topBowler = officialBowlers.rankings[0];

  const statCards = [
    { label: "Deliveries Analyzed", value: "200,999", sub: "100% Legal Ball Filtered", icon: Target, color: "text-blue-400" },
    { label: "Matches Evaluated", value: "883", sub: "IPL & T20I (2022–2026)", icon: ShieldCheck, color: "text-purple-400" },
    { label: "Pressure Deliveries", value: "50,031", sub: "Top 25% Expected Leverage", icon: Flame, color: "text-[#E83A82]" },
    { label: "Evaluated Players", value: "1,263", sub: "Bayesian Empirical Shrinkage", icon: TrendingUp, color: "text-amber-400" },
  ];

  return (
    <div className="space-y-8">
      {/* Hero Banner */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-[#0F1A36] via-[#162347] to-[#0A1128] border border-[#1E2C52] p-8 shadow-2xl">
        <div className="absolute top-0 right-0 w-96 h-96 bg-gradient-to-bl from-[#E83A82]/15 via-transparent to-transparent rounded-full blur-3xl pointer-events-none" />
        <div className="relative z-10 max-w-3xl space-y-4">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-[#E83A82]/20 border border-[#E83A82]/40 text-[#FF5E9E] text-xs font-semibold tracking-wider uppercase">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Rajasthan Royals SupeRR Selector Season 2</span>
          </div>
          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-extrabold tracking-tight text-white leading-tight">
            Winning the Inches That Decide the <span className="bg-gradient-to-r from-[#FF5E9E] to-[#E0AA3E] bg-clip-text text-transparent">IPL</span>
          </h1>
          <p className="text-slate-300 text-sm sm:text-base leading-relaxed">
            Conventional cricket metrics conflate garbage-time stat padding with high-stakes composure. 
            <strong className="text-white"> SupeRR Pressure Intelligence</strong> decouples phase from leverage, 
            applies context-adjusted Bayesian shrinkage, and pinpoints the most reliable clutch performers for Rajasthan Royals’ IPL 2027 squad.
          </p>
          <div className="pt-2 flex flex-wrap gap-3">
            <Link 
              href="/rr-auction"
              className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-lg bg-[#E83A82] hover:bg-[#d62870] text-white text-sm font-bold shadow-lg shadow-pink-500/30 transition-all"
            >
              <Zap className="w-4 h-4" />
              <span>Explore RR Auction Intelligence</span>
              <ArrowRight className="w-4 h-4 ml-1" />
            </Link>
            <Link 
              href="/methodology"
              className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-lg bg-[#0F1A36] hover:bg-[#1E2C52] border border-[#1E2C52] text-slate-200 text-sm font-semibold transition-all"
            >
              <span>Methodology & Proof</span>
            </Link>
          </div>
        </div>
      </div>

      {/* KPI Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((card, i) => {
          const Icon = card.icon;
          return (
            <div key={i} className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-5 hover:border-[#255394] transition-all">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-400">{card.label}</span>
                <Icon className={`w-5 h-5 ${card.color}`} />
              </div>
              <div className="mt-3">
                <span className="text-2xl sm:text-3xl font-extrabold text-white">{card.value}</span>
                <span className="block text-[11px] text-slate-400 mt-0.5">{card.sub}</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Headline Performers */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Top Batter Card */}
        <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-6 relative overflow-hidden group hover:border-[#E83A82]/50 transition-all">
          <div className="flex items-center justify-between pb-4 border-b border-[#1E2C52]">
            <div className="flex items-center space-x-2">
              <Award className="w-5 h-5 text-amber-400" />
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400">#1 Rated Pressure Batter</span>
            </div>
            <span className="px-2.5 py-0.5 rounded text-[11px] font-bold bg-pink-500/20 text-[#FF5E9E] border border-pink-500/30">
              P(Top 10): {(topBatter.probability_top_10 * 100).toFixed(1)}%
            </span>
          </div>

          <div className="mt-4 flex items-start justify-between">
            <div>
              <h3 className="text-2xl font-black text-white">{topBatter.player_name}</h3>
              <p className="text-xs text-slate-400 mt-1">
                Player ID: <span className="font-mono text-slate-300">{topBatter.player_id}</span> • Archetype: <span className="text-amber-400 font-semibold">{topBatter.primary_archetype}</span>
              </p>
            </div>
            <div className="text-right">
              <span className="text-xs text-slate-400 block">Posterior Mean</span>
              <span className="text-2xl font-black text-[#FF5E9E]">+{topBatter.posterior_mean.toFixed(4)}</span>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3 mt-5 pt-4 border-t border-[#1E2C52]/60 text-center">
            <div className="bg-[#080D1F] p-2.5 rounded-lg border border-[#1E2C52]">
              <span className="text-[10px] text-slate-400 uppercase block font-semibold">90% Credible Int</span>
              <span className="text-xs font-mono font-bold text-slate-200">[{topBatter.credible_interval_90[0]}, {topBatter.credible_interval_90[1]}]</span>
            </div>
            <div className="bg-[#080D1F] p-2.5 rounded-lg border border-[#1E2C52]">
              <span className="text-[10px] text-slate-400 uppercase block font-semibold">Pressure Balls</span>
              <span className="text-xs font-bold text-slate-200">{topBatter.pressure_balls} balls</span>
            </div>
            <div className="bg-[#080D1F] p-2.5 rounded-lg border border-[#1E2C52]">
              <span className="text-[10px] text-slate-400 uppercase block font-semibold">Reliability</span>
              <span className="text-xs font-bold text-emerald-400">{topBatter.reliability_score} / 100</span>
            </div>
          </div>

          <div className="mt-4 flex justify-end">
            <Link href="/batting" className="inline-flex items-center text-xs font-bold text-[#FF5E9E] hover:text-white transition-colors">
              <span>View Full Batting Rankings</span>
              <ChevronRight className="w-3.5 h-3.5 ml-0.5" />
            </Link>
          </div>
        </div>

        {/* Top Bowler Card */}
        <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-6 relative overflow-hidden group hover:border-[#255394]/70 transition-all">
          <div className="flex items-center justify-between pb-4 border-b border-[#1E2C52]">
            <div className="flex items-center space-x-2">
              <Award className="w-5 h-5 text-blue-400" />
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400">#1 Rated Pressure Bowler</span>
            </div>
            <span className="px-2.5 py-0.5 rounded text-[11px] font-bold bg-blue-500/20 text-blue-300 border border-blue-500/30">
              P(Top 10): {(topBowler.probability_top_10 * 100).toFixed(1)}%
            </span>
          </div>

          <div className="mt-4 flex items-start justify-between">
            <div>
              <h3 className="text-2xl font-black text-white">{topBowler.player_name}</h3>
              <p className="text-xs text-slate-400 mt-1">
                Player ID: <span className="font-mono text-slate-300">{topBowler.player_id}</span> • Archetype: <span className="text-blue-300 font-semibold">{topBowler.primary_archetype}</span>
              </p>
            </div>
            <div className="text-right">
              <span className="text-xs text-slate-400 block">Posterior Mean</span>
              <span className="text-2xl font-black text-blue-400">{topBowler.posterior_mean.toFixed(4)}</span>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3 mt-5 pt-4 border-t border-[#1E2C52]/60 text-center">
            <div className="bg-[#080D1F] p-2.5 rounded-lg border border-[#1E2C52]">
              <span className="text-[10px] text-slate-400 uppercase block font-semibold">90% Credible Int</span>
              <span className="text-xs font-mono font-bold text-slate-200">[{topBowler.credible_interval_90[0]}, {topBowler.credible_interval_90[1]}]</span>
            </div>
            <div className="bg-[#080D1F] p-2.5 rounded-lg border border-[#1E2C52]">
              <span className="text-[10px] text-slate-400 uppercase block font-semibold">Pressure Balls</span>
              <span className="text-xs font-bold text-slate-200">{topBowler.pressure_balls} balls</span>
            </div>
            <div className="bg-[#080D1F] p-2.5 rounded-lg border border-[#1E2C52]">
              <span className="text-[10px] text-slate-400 uppercase block font-semibold">Reliability</span>
              <span className="text-xs font-bold text-emerald-400">{topBowler.reliability_score} / 100</span>
            </div>
          </div>

          <div className="mt-4 flex justify-end">
            <Link href="/bowling" className="inline-flex items-center text-xs font-bold text-blue-400 hover:text-white transition-colors">
              <span>View Full Bowling Rankings</span>
              <ChevronRight className="w-3.5 h-3.5 ml-0.5" />
            </Link>
          </div>
        </div>
      </div>

      {/* Rajasthan Royals Recruitment Snapshot */}
      <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-[#1E2C52] gap-2">
          <div>
            <h2 className="text-lg font-bold text-white flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded-full bg-[#E83A82]" />
              <span>Rajasthan Royals Squad Weakness Diagnosis</span>
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">Empirically extracted across 76 historical RR IPL matches (2022–2026)</p>
          </div>
          <Link 
            href="/rr-auction"
            className="text-xs font-bold text-[#FF5E9E] hover:underline flex items-center"
          >
            <span>Open RR Recruitment Engine</span>
            <ChevronRight className="w-3.5 h-3.5 ml-0.5" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
          {rrAuction.rr_weakness_profile.identified_squad_gaps.slice(0, 3).map((gap: any, i: number) => (
            <div key={i} className="bg-[#080D1F] border border-[#1E2C52] rounded-lg p-4 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-extrabold text-white">{gap.role_needed}</span>
                <span className={`text-[10px] font-bold px-2 py-0.5 rounded ${
                  gap.severity === 'CRITICAL' ? 'bg-red-500/20 text-red-400 border border-red-500/30' : 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                }`}>
                  {gap.severity}
                </span>
              </div>
              <p className="text-xs text-slate-300 font-mono">{gap.stat_evidence}</p>
              <p className="text-[11px] text-slate-400">{gap.tactical_requirement}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
