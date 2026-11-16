"use client";

import { useState } from "react";
import { playerProfiles } from "@/lib/data";
import { Layers, ShieldCheck, Target, Zap, ChevronRight } from "lucide-react";
import Link from "next/link";

export default function ArchetypesPage() {
  const [selectedRole, setSelectedRole] = useState<string>("ALL");

  const profilesMap = playerProfiles as Record<string, any>;
  const players = Object.values(profilesMap);

  const battingArchetypes = [
    { name: "Chase Finisher", desc: "Executes overs 16–20 in second innings under high leverage with boundary hunting.", count: 0, icon: Zap },
    { name: "Rescuer", desc: "Rebuilds after early collapses (>= 3 wickets lost in overs 1-10) without stalling run rate.", count: 0, icon: Target },
    { name: "Collapse Stabiliser", desc: "Batting anchor that minimizes dismissal hazard during severe batting collapses.", count: 0, icon: ShieldCheck },
    { name: "Powerplay Pressure Opener", desc: "Attacks new-ball bowling under elevated early leverage against swing.", count: 0, icon: Layers },
  ];

  const bowlingArchetypes = [
    { name: "Closer", desc: "Death-over specialist executing yorkers and cutters under high leverage.", count: 0, icon: Zap },
    { name: "Wicket Breaker", desc: "Delivers crucial breakthrough wickets in game-defining critical moments (EL >= P90).", count: 0, icon: Target },
    { name: "Squeeze Bowler", desc: "Middle-overs run suppressor generating compounding dot-ball pressure.", count: 0, icon: ShieldCheck },
    { name: "Middle-over Controller", desc: "Sustained positive performance and control throughout overs 7–15.", count: 0, icon: Layers },
  ];

  // Count players
  players.forEach((p: any) => {
    const arch = p.primary_archetype;
    battingArchetypes.forEach(a => { if (a.name === arch) a.count++; });
    bowlingArchetypes.forEach(a => { if (a.name === arch) a.count++; });
  });

  return (
    <div className="space-y-8">
      <div className="border-b border-[#1E2C52] pb-6">
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Pressure Archetype Taxonomy</h1>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          Decomposing 1-dimensional rankings into situational tactical profiles for auction recruitment.
        </p>
      </div>

      {/* Batting Archetypes Grid */}
      <div className="space-y-4">
        <h2 className="text-lg font-bold text-white flex items-center space-x-2">
          <span className="w-2.5 h-2.5 rounded-full bg-[#E83A82]" />
          <span>Batting Pressure Archetypes</span>
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {battingArchetypes.map((a, i) => {
            const Icon = a.icon;
            return (
              <div key={i} className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-5 space-y-3 hover:border-[#E83A82]/50 transition-all">
                <div className="flex items-center justify-between">
                  <div className="w-8 h-8 rounded-lg bg-pink-500/10 border border-pink-500/20 flex items-center justify-center text-[#FF5E9E]">
                    <Icon className="w-4 h-4" />
                  </div>
                  <span className="text-xs font-bold font-mono text-slate-300 bg-[#080D1F] px-2 py-0.5 rounded">
                    {a.count} players
                  </span>
                </div>
                <div>
                  <h3 className="font-extrabold text-white text-base">{a.name}</h3>
                  <p className="text-xs text-slate-400 mt-1 leading-relaxed">{a.desc}</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Bowling Archetypes Grid */}
      <div className="space-y-4">
        <h2 className="text-lg font-bold text-white flex items-center space-x-2">
          <span className="w-2.5 h-2.5 rounded-full bg-blue-500" />
          <span>Bowling Pressure Archetypes</span>
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {bowlingArchetypes.map((a, i) => {
            const Icon = a.icon;
            return (
              <div key={i} className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-5 space-y-3 hover:border-blue-500/50 transition-all">
                <div className="flex items-center justify-between">
                  <div className="w-8 h-8 rounded-lg bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
                    <Icon className="w-4 h-4" />
                  </div>
                  <span className="text-xs font-bold font-mono text-slate-300 bg-[#080D1F] px-2 py-0.5 rounded">
                    {a.count} players
                  </span>
                </div>
                <div>
                  <h3 className="font-extrabold text-white text-base">{a.name}</h3>
                  <p className="text-xs text-slate-400 mt-1 leading-relaxed">{a.desc}</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
