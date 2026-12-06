import { useGetSoulsQuery } from "../../shared/api/platformApi";
export function VisionHome(){
  const {data:souls,isLoading,isError}=useGetSoulsQuery();
  if(isLoading)return <p role="status">Loading BLVCVision…</p>;
  if(isError)return <p role="alert">Unable to load the Nexus soul registry.</p>;
  const vision=souls?.find(s=>s.id==="blvc-vision");
  return <section><p className="text-xs uppercase tracking-widest text-[var(--nexus-accent)]">Active Product</p><h1 className="text-3xl">BLVCVision</h1><p className="text-[var(--nexus-muted)]">Basketball analytics powered by <strong>{vision?.engine??"CourtVision"}</strong>.</p></section>;
}
