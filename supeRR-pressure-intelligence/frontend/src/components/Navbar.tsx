"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { 
  Flame, 
  BarChart3, 
  ShieldAlert, 
  UserCheck, 
  Activity, 
  PlayCircle, 
  Layers, 
  ShoppingBag, 
  BookOpen
} from "lucide-react";

export default function Navbar() {
  const pathname = usePathname();

  const navItems = [
    { href: "/", label: "Executive Dashboard", icon: Flame },
    { href: "/batting", label: "Batting Intelligence", icon: BarChart3 },
    { href: "/bowling", label: "Bowling Intelligence", icon: ShieldAlert },
    { href: "/players", label: "Player Profiles", icon: UserCheck },
    { href: "/pressure-explorer", label: "Pressure Explorer", icon: Activity },
    { href: "/match-replay", label: "Match Replay", icon: PlayCircle },
    { href: "/archetypes", label: "Archetypes", icon: Layers },
    { href: "/rr-auction", label: "RR Auction Intelligence", icon: ShoppingBag, highlight: true },
    { href: "/methodology", label: "Methodology & Validation", icon: BookOpen },
  ];

  return (
    <nav className="sticky top-0 z-50 bg-[#0A1128]/95 backdrop-blur border-b border-[#1E2C52]">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center space-x-3">
            <Link href="/" className="flex items-center space-x-2">
              <div className="w-9 h-9 rounded-lg bg-gradient-to-tr from-[#E83A82] to-[#255394] flex items-center justify-center font-bold text-white shadow-lg shadow-pink-500/20">
                RR
              </div>
              <div>
                <span className="font-extrabold text-lg text-white tracking-wide">Supe<span className="text-[#E83A82]">RR</span></span>
                <span className="text-xs uppercase tracking-widest block text-slate-400 font-semibold">Pressure Intelligence</span>
              </div>
            </Link>
          </div>

          <div className="hidden lg:flex items-center space-x-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-all ${
                    isActive
                      ? "bg-[#E83A82] text-white shadow-md shadow-pink-500/30"
                      : item.highlight
                      ? "text-[#FF5E9E] hover:bg-[#1E2C52] border border-[#E83A82]/40"
                      : "text-slate-300 hover:text-white hover:bg-[#0F1A36]"
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </div>
        </div>
      </div>
      {/* Mobile scroll bar for small screens */}
      <div className="lg:hidden flex overflow-x-auto space-x-2 px-4 py-2 border-t border-[#1E2C52] bg-[#080D1F]">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`whitespace-nowrap flex items-center space-x-1 px-2.5 py-1 rounded text-xs font-medium ${
                isActive ? "bg-[#E83A82] text-white" : "text-slate-300 bg-[#0F1A36]"
              }`}
            >
              <Icon className="w-3 h-3" />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
