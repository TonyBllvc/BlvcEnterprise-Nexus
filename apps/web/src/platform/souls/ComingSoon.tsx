import { useParams } from "@tanstack/react-router";
export function ComingSoon(){
  const params=useParams({strict:false});
  return <section className="mx-auto max-w-3xl rounded-xl border border-white/10 bg-[var(--nexus-surface)] p-8"><p className="text-xs uppercase tracking-widest text-[var(--nexus-accent)]">Coming Soon</p><h1 className="text-2xl">{String(params.soul??"Reserved").replaceAll("-"," ")}</h1><p className="text-[var(--nexus-muted)]">Reserved for a future approved stage.</p></section>;
}
