"use client";

import { useState } from "react";
import { matchReplays } from "@/lib/data";
import { PlayCircle, ShieldCheck, Zap, Activity } from "lucide-react";
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  Tooltip, 
  ResponsiveContainer, 
  CartesianGrid 
} from "recharts";

export default function MatchReplayPage() {
  const replaysMap = matchReplays as Record<string, any>;
  const matchIds = Object.keys(replaysMap);

  const [selectedMatchId, setSelectedMatchId] = useState<string>(matchIds[0] || "");
  const [selectedInnings, setSelectedInnings] = useState<number>(2);

  const currentMatch = replaysMap[selectedMatchId];

  const balls = currentMatch?.deliveries?.filter((d: any) => d.innings === selectedInnings) || [];

  // Prepare chart data
  const chartData = balls.map((b: any, index: number) => ({
    ballIdx: index + 1,
    overBall: `${b.over}.${b.ball}`,
    winProb: (b.win_prob * 100).toFixed(1),
    leverage: (b.expected_leverage * 100).toFixed(2),
    striker: b.striker,
    bowler: b.bowler,
    runs: b.runs,
    score: `${b.score}/${b.wickets}`
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#1E2C52] pb-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Interactive Ball-by-Ball Match Replay</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Real match state progression, win probability fluctuations, and delivery-level Expected Leverage.
          </p>
        </div>

        {/* Match Selectors */}
        <div className="flex items-center gap-3">
          <select 
            value={selectedMatchId}
            onChange={(e) => setSelectedMatchId(e.target.value)}
            className="px-3 py-2 text-xs rounded-lg bg-[#0F1A36] border border-[#1E2C52] text-white focus:outline-none focus:border-[#E83A82]"
          >
            {matchIds.map(mid => {
              const m = replaysMap[mid];
              return (
                <option key={mid} value={mid}>
                  Match #{mid} ({m.team1} vs {m.team2})
                </option>
              );
            })}
          </select>
          <div className="flex bg-[#0F1A36] border border-[#1E2C52] rounded-lg p-0.5">
            <button
              onClick={() => setSelectedInnings(1)}
              className={`px-3 py-1.5 text-xs font-bold rounded ${selectedInnings === 1 ? 'bg-[#E83A82] text-white' : 'text-slate-400'}`}
            >
              Inn 1
            </button>
            <button
              onClick={() => setSelectedInnings(2)}
              className={`px-3 py-1.5 text-xs font-bold rounded ${selectedInnings === 2 ? 'bg-[#E83A82] text-white' : 'text-slate-400'}`}
            >
              Inn 2
            </button>
          </div>
        </div>
      </div>

      {currentMatch && (
        <div className="space-y-6">
          {/* Match Banner */}
          <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div>
              <span className="text-xs text-slate-400 uppercase font-bold tracking-wider">{currentMatch.competition} • {currentMatch.match_date}</span>
              <h2 className="text-xl sm:text-2xl font-black text-white mt-0.5">
                {currentMatch.team1} vs {currentMatch.team2}
              </h2>
              <p className="text-xs text-emerald-400 font-semibold mt-1">{currentMatch.result}</p>
            </div>
            <div className="text-right">
              <span className="text-[11px] text-slate-400 block">Deliveries Recorded</span>
              <span className="text-lg font-bold font-mono text-white">{balls.length} in Innings {selectedInnings}</span>
            </div>
          </div>

          {/* Win Probability & Leverage Progression Chart */}
          <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl p-6 space-y-4">
            <h3 className="text-base font-bold text-white flex items-center space-x-2">
              <Activity className="w-4 h-4 text-[#FF5E9E]" />
              <span>Win Probability (%) & Expected Leverage Spikes</span>
            </h3>
            <div className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E2C52" />
                  <XAxis dataKey="overBall" stroke="#64748B" fontSize={11} interval={10} />
                  <YAxis stroke="#64748B" fontSize={11} domain={[0, 100]} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: "#0A1128", borderColor: "#1E2C52", borderRadius: "8px", fontSize: "12px" }}
                  />
                  <Line type="monotone" dataKey="winProb" stroke="#E83A82" name="Win Prob (%)" strokeWidth={2.5} dot={false} />
                  <Line type="monotone" dataKey="leverage" stroke="#00F0FF" name="Expected Leverage (x100)" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Ball by Ball Feed */}
          <div className="bg-[#0F1A36] border border-[#1E2C52] rounded-xl overflow-hidden">
            <div className="p-4 bg-[#0A1128] border-b border-[#1E2C52]">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                Ball-by-Ball Leverage & WPA Log (Innings {selectedInnings})
              </h3>
            </div>
            <div className="max-h-96 overflow-y-auto divide-y divide-[#1E2C52]/50">
              {balls.map((b: any, i: number) => (
                <div key={i} className="px-4 py-2.5 flex items-center justify-between text-xs hover:bg-[#162347]/50">
                  <div className="flex items-center space-x-3">
                    <span className="font-mono font-bold text-[#E83A82] w-10">{b.over}.{b.ball}</span>
                    <div>
                      <span className="text-white font-semibold">{b.striker}</span>
                      <span className="text-slate-400 text-[11px] ml-1">vs {b.bowler}</span>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <span className="font-mono text-slate-300">{b.score}/{b.wickets}</span>
                    <span className={`font-bold px-2 py-0.5 rounded text-[11px] ${
                      b.runs === 4 || b.runs === 6 ? 'bg-pink-500/20 text-[#FF5E9E]' :
                      b.is_wicket ? 'bg-red-500/20 text-red-400' :
                      'bg-[#080D1F] text-slate-300'
                    }`}>
                      {b.is_wicket ? 'WICKET' : `${b.runs} runs`}
                    </span>
                    <span className="text-[11px] font-mono text-slate-400 w-16 text-right">
                      WP: {(b.win_prob * 100).toFixed(0)}%
                    </span>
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
