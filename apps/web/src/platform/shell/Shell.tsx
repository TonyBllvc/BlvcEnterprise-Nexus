import type { PropsWithChildren } from "react";
import { Bell,ChevronRight,LayoutDashboard } from "lucide-react";
import { useGetLivenessQuery,useGetOverallReadinessQuery } from "../../shared/api/platformApi";
export function Shell({children}:PropsWithChildren){
  const {data:live}=useGetLivenessQuery();
  const {data:ready}=useGetOverallReadinessQuery();
  return <div className="min-h-screen bg-[var(--nexus-background)] text-[var(--nexus-text)]">
    <header className="flex h-16 items-center border-b border-white/10 px-5">
      <div className="flex items-center gap-3"><div className="grid h-9 w-9 place-items-center rounded-lg bg-[var(--nexus-primary)]"><LayoutDashboard size={18}/></div><div><p className="text-sm font-semibold">BlvcEnterprise Nexus</p><p className="text-xs text-[var(--nexus-muted)]">Intelligence &amp; Decision Platform</p></div></div>
      <div className="ml-auto flex items-center gap-3 text-xs"><span>API: {live?.status??"loading"}</span><span>Ready: {ready?.status??"loading"}</span><Bell size={18} aria-label="Notifications"/></div>
    </header>
    <div className="grid min-h-[calc(100vh-4rem)] grid-cols-1 md:grid-cols-[240px_1fr]">
      <aside className="border-r border-white/10 p-4"><p className="mb-3 text-xs uppercase tracking-widest text-[var(--nexus-muted)]">Souls</p><nav className="space-y-2"><a href="/vision" className="flex items-center justify-between rounded-lg bg-[var(--nexus-primary)] px-3 py-2 text-sm">BLVCVision<ChevronRight size={16}/></a>{["BLVCTrader","BLVCScope","Soul 04","Soul 05"].map(name=><a key={name} href={`/${name.toLowerCase().replaceAll(" ","-")}`} className="flex items-center justify-between rounded-lg px-3 py-2 text-sm text-[var(--nexus-muted)]">{name}<span className="text-[10px]">Soon</span></a>)}</nav></aside>
      <main className="p-5 md:p-8">{children}</main>
    </div>
  </div>;
}
