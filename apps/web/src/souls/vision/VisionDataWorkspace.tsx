import { useState } from "react";
import {
  useApplyImportMutation,
  useGetCompetitionsQuery,
  useGetFixturesQuery,
  useImportDatasetMutation,
  type ImportReceipt,
} from "../../shared/api/visionApi";

async function fileToBase64(file: File): Promise<string> {
  const bytes = new Uint8Array(await file.arrayBuffer());
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary);
}

export function VisionDataWorkspace() {
  const { data: competitions = [], isLoading } = useGetCompetitionsQuery();
  const { data: fixtures = [] } = useGetFixturesQuery();
  const [importDataset] = useImportDatasetMutation();
  const [applyImport] = useApplyImportMutation();
  const [receipt, setReceipt] = useState<ImportReceipt | null>(null);
  const [secret, setSecret] = useState("");
  const [status, setStatus] = useState("");

  async function submitFile(file: File) {
    setStatus("Importing preview...");
    const result = await importDataset({
      filename: file.name,
      media_type: file.type || (file.name.endsWith(".csv") ? "text/csv" : "application/json"),
      content_base64: await fileToBase64(file),
    });
    if ("data" in result && result.data) {
      setReceipt(result.data);
      setStatus("Preview staged");
    } else {
      setStatus("Import validation failed");
    }
  }

  async function applyCanonical() {
    if (!receipt) return;
    setStatus("Applying canonically...");
    const result = await applyImport({
      dataset_id: receipt.dataset_id,
      confirmation: "APPLY_CANONICAL",
      operatorSecret: secret,
    });
    if ("data" in result) setStatus("Canonical apply complete");
    else setStatus("Apply denied or unavailable");
    setSecret("");
  }

  return (
    <main className="grid gap-6">
      <header>
        <p className="text-xs uppercase tracking-widest text-[var(--nexus-accent)]">Data Core</p>
        <h1 className="text-3xl">BLVCVision Data Workspace</h1>
      </header>
      <section aria-labelledby="imports-title" className="grid gap-3">
        <h2 id="imports-title" className="text-xl">Import preview</h2>
        <input
          aria-label="Select JSON or CSV basketball data"
          type="file"
          accept=".json,.csv,application/json,text/csv"
          onChange={(event) => {
            const file = event.target.files?.[0];
            if (file) void submitFile(file);
          }}
        />
        <p role="status">{status}</p>
        {receipt && (
          <div className="grid gap-3 rounded border p-4">
            <p><strong>Dataset:</strong> {receipt.dataset_id}</p>
            <p><strong>SHA-256:</strong> {receipt.sha256}</p>
            <p><strong>Valid records:</strong> {receipt.quality.valid_records}</p>
            {receipt.quarantine.map((item) => (
              <p key={item.pointer} className="text-sm"><strong>{item.pointer}</strong>: {item.message}</p>
            ))}
            <label className="grid gap-1">
              Local operator secret
              <input
                type="password"
                value={secret}
                onChange={(event) => setSecret(event.target.value)}
                autoComplete="off"
              />
            </label>
            <button type="button" onClick={() => void applyCanonical()} disabled={!secret}>
              Apply canonically
            </button>
          </div>
        )}
      </section>
      <section aria-labelledby="canonical-title" className="grid gap-3">
        <h2 id="canonical-title" className="text-xl">Canonical data</h2>
        {isLoading ? <p role="status">Loading competitions...</p> : (
          <ul>{competitions.map((item) => <li key={item.id}>{item.name}</li>)}</ul>
        )}
        <h3>Fixtures</h3>
        {fixtures.length === 0 ? <p>No canonical fixtures.</p> : (
          <ul>{fixtures.map((item) => <li key={item.id}>{item.external_id} — {item.status}</li>)}</ul>
        )}
      </section>
    </main>
  );
}
