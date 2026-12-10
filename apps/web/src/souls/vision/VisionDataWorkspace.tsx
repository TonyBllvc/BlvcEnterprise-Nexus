import { useState } from "react";
import {
  useApproveDecisionMutation,
  useApplyImportMutation,
  useGetApplyOperationQuery,
  useGetCompetitionsQuery,
  useGetFixturesQuery,
  useGetImportItemsQuery,
  useGetReconciliationDecisionsQuery,
  useGetStorageOrphansQuery,
  useImportDatasetMutation,
  useRejectDecisionMutation,
  useReconcileOrphansMutation,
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
  const [approveDecision] = useApproveDecisionMutation();
  const [rejectDecision] = useRejectDecisionMutation();
  const [reconcileOrphans] = useReconcileOrphansMutation();
  const [receipt, setReceipt] = useState<ImportReceipt | null>(null);
  const [secret, setSecret] = useState("");
  const [status, setStatus] = useState("");
  const [operationKey, setOperationKey] = useState("");
  const [decisionEntityIds, setDecisionEntityIds] = useState<Record<string, string>>({});
  const [reconciliationStatus, setReconciliationStatus] = useState("");
  const [orphanStatus, setOrphanStatus] = useState("");
  const { data: items = [] } = useGetImportItemsQuery(receipt?.dataset_id ?? "", {
    skip: !receipt,
  });
  const { data: decisions = [] } = useGetReconciliationDecisionsQuery();
  const { data: operation } = useGetApplyOperationQuery(operationKey, {
    skip: !operationKey,
  });
  const { data: orphans = [] } = useGetStorageOrphansQuery();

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
      setOperationKey("");
    } else {
      const errorData =
        "error" in result &&
        result.error &&
        "data" in result.error &&
        typeof result.error.data === "object" &&
        result.error.data !== null &&
        "receipt" in result.error.data
          ? (result.error.data as { receipt: ImportReceipt }).receipt
          : null;
      if (errorData) setReceipt(errorData);
      setStatus("Import validation failed");
    }
  }

  async function applyCanonical() {
    if (!receipt) return;
    setStatus("Applying canonically...");
    const result = await applyImport({
      dataset_id: receipt.dataset_id,
      confirmation: "APPLY_CANONICAL",
      idempotency_key: `dataset:${receipt.dataset_id}`,
      operatorSecret: secret,
    });
    if ("data" in result && result.data) {
      setOperationKey(result.data.operation_key);
      setStatus("Canonical apply complete");
    } else setStatus("Apply denied or unavailable");
    setSecret("");
  }

  async function approveCanonicalIdentity(decisionId: string) {
    const canonicalEntityId = decisionEntityIds[decisionId]?.trim();
    if (!canonicalEntityId) {
      setReconciliationStatus("Enter the approved canonical entity ID.");
      return;
    }
    const result = await approveDecision({
      decision_id: decisionId,
      canonical_entity_id: canonicalEntityId,
      operatorSecret: secret,
    });
    setReconciliationStatus(
      "data" in result && result.data ? "Identity decision approved." : "Identity decision denied or unavailable.",
    );
    setSecret("");
  }

  async function rejectCanonicalIdentity(decisionId: string) {
    const result = await rejectDecision({
      decision_id: decisionId,
      operatorSecret: secret,
    });
    setReconciliationStatus(
      "data" in result && result.data ? "Identity decision rejected." : "Identity decision denied or unavailable.",
    );
    setSecret("");
  }

  async function reconcileRawStorage() {
    const result = await reconcileOrphans({ operatorSecret: secret });
    setOrphanStatus(
      "data" in result && result.data
        ? `Reconciliation report: ${result.data.discovered} discovered.`
        : "Storage reconciliation denied or unavailable.",
    );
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
            <p><strong>Import state:</strong> {receipt.state}</p>
            {receipt.quarantine.map((item) => (
              <p key={`${item.pointer}-${item.record_id}`} className="text-sm">
                <strong>{item.pointer}</strong>: {item.message}
              </p>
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
            <button
              type="button"
              onClick={() => void applyCanonical()}
              disabled={!secret || receipt.state !== "staged"}
            >
              Apply canonically
            </button>
          </div>
        )}
        {items.length > 0 && (
          <div className="grid gap-2 rounded border p-4">
            <h3 className="font-semibold">Record outcomes</h3>
            {items.map((item) => (
              <p key={item.id}>
                <strong>{item.record_identity}</strong>: {item.validation_state} ({item.checkpoint})
              </p>
            ))}
          </div>
        )}
        {operation && (
          <p role="status">
            Apply operation <strong>{operation.operation_key}</strong>: {operation.state}
            {operation.error_code ? ` — ${operation.error_code}` : ""}
          </p>
        )}
      </section>
      <section aria-labelledby="reconciliation-title" className="grid gap-3">
        <h2 id="reconciliation-title" className="text-xl">Identity reconciliation</h2>
        {decisions.filter((decision) => decision.decision_state !== "approved" && decision.decision_state !== "rejected").length === 0 ? (
          <p>No unresolved identity decisions.</p>
        ) : (
          decisions
            .filter((decision) => decision.decision_state !== "approved" && decision.decision_state !== "rejected")
            .map((decision) => (
              <div key={decision.id} className="grid gap-2 rounded border p-4">
                <p><strong>{decision.entity_type}</strong>: {decision.submitted_identity}</p>
                <p>State: {decision.decision_state}</p>
                <ul>
                  {decision.candidates.map((candidate) => (
                    <li key={candidate.entity_id}>{candidate.entity_id}</li>
                  ))}
                </ul>
                <label className="grid gap-1">
                  Approved canonical entity ID
                  <input
                    value={decisionEntityIds[decision.id] ?? ""}
                    onChange={(event) =>
                      setDecisionEntityIds((current) => ({
                        ...current,
                        [decision.id]: event.target.value,
                      }))
                    }
                  />
                </label>
                <div className="flex gap-2">
                  <button type="button" onClick={() => void approveCanonicalIdentity(decision.id)}>
                    Approve
                  </button>
                  <button type="button" onClick={() => void rejectCanonicalIdentity(decision.id)}>
                    Reject
                  </button>
                </div>
              </div>
            ))
        )}
        <p role="status">{reconciliationStatus}</p>
      </section>
      <section aria-labelledby="recovery-title" className="grid gap-3">
        <h2 id="recovery-title" className="text-xl">Raw storage recovery</h2>
        <button type="button" onClick={() => void reconcileRawStorage()} disabled={!secret}>
          Reconcile raw storage
        </button>
        <p role="status">{orphanStatus}</p>
        {orphans.length === 0 ? <p>No storage orphan records.</p> : (
          <ul>
            {orphans.map((orphan) => (
              <li key={orphan.id}>{orphan.storage_key}: {orphan.reason} ({orphan.state})</li>
            ))}
          </ul>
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
