import { createApi, fetchBaseQuery } from "@reduxjs/toolkit/query/react";

const baseUrl = import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") ?? "http://127.0.0.1:18000";

export type ImportReceipt = {
  import_id: string;
  dataset_id: string;
  state: string;
  sha256: string;
  byte_length: number;
  quality: {
    received_records: number;
    valid_records: number;
    quarantined_records: number;
    completeness: string;
  };
  quarantine: Array<{
    record_id: string;
    pointer: string;
    submitted_value?: unknown;
    validation_code: string;
    message: string;
  }>;
};

export type ImportItem = {
  id: string;
  item_type: string;
  record_identity: string;
  validation_state: string;
  checkpoint: string;
  candidate_payload: Record<string, unknown> | null;
  quarantine: ImportReceipt["quarantine"];
  error_code: string | null;
  error_message: string | null;
};

export type ReconciliationDecision = {
  id: string;
  entity_type: string;
  submitted_identity: string;
  source_id: string | null;
  context: Record<string, unknown>;
  candidates: Array<{ entity_type: string; entity_id: string }>;
  decision_state: string;
  canonical_entity_type: string | null;
  canonical_entity_id: string | null;
  actor: string | null;
  decided_at: string | null;
};

export type ApplyOperation = {
  operation_key: string;
  state: string;
  result: Record<string, unknown> | null;
  error_code: string | null;
  recovery: Record<string, unknown>;
  attempt_count: number;
  started_at: string | null;
  completed_at: string | null;
};

export type StorageOrphan = {
  id: string;
  storage_key: string;
  original_filename: string | null;
  sha256: string;
  byte_length: number;
  media_type: string | null;
  reason: string;
  state: string;
};

export type ApplyResult = {
  dataset_id: string;
  state: string;
  fixture_ids: string[];
  applied_records: number;
  operation_key: string;
};

export const visionApi = createApi({
  reducerPath: "visionApi",
  baseQuery: fetchBaseQuery({ baseUrl }),
  tagTypes: ["Canonical", "Import", "Reconciliation", "Operation", "Orphan"],
  endpoints: (builder) => ({
    getCompetitions: builder.query<Array<{ id: string; external_id: string; name: string }>, void>({
      query: () => "/api/v1/vision/competitions",
      providesTags: ["Canonical"],
    }),
    getFixtures: builder.query<Array<{ id: string; external_id: string; status: string }>, void>({
      query: () => "/api/v1/vision/fixtures",
      providesTags: ["Canonical"],
    }),
    importDataset: builder.mutation<ImportReceipt, { filename: string; media_type: string; content_base64: string }>({
      query: (body) => ({ url: "/api/v1/vision/imports", method: "POST", body }),
      invalidatesTags: ["Import"],
    }),
    getImportItems: builder.query<ImportItem[], string>({
      query: (datasetId) => `/api/v1/vision/imports/${encodeURIComponent(datasetId)}/items`,
      providesTags: ["Import"],
    }),
    getReconciliationDecisions: builder.query<ReconciliationDecision[], void>({
      query: () => "/api/v1/vision/reconciliation-decisions",
      providesTags: ["Reconciliation"],
    }),
    getApplyOperation: builder.query<ApplyOperation, string>({
      query: (operationKey) => `/api/v1/vision/operations/${encodeURIComponent(operationKey)}`,
      providesTags: ["Operation"],
    }),
    getStorageOrphans: builder.query<StorageOrphan[], void>({
      query: () => "/api/v1/vision/storage/orphans",
      providesTags: ["Orphan"],
    }),
    applyImport: builder.mutation<ApplyResult, { dataset_id: string; confirmation: "APPLY_CANONICAL"; idempotency_key?: string; operatorSecret: string }>({
      query: ({ operatorSecret, ...body }) => ({
        url: "/api/v1/vision/apply",
        method: "POST",
        headers: { "X-Nexus-Operator-Secret": operatorSecret },
        body,
      }),
      invalidatesTags: ["Canonical", "Import"],
    }),
    approveDecision: builder.mutation<{ decision_id: string; decision_state: string }, { decision_id: string; canonical_entity_id: string; operatorSecret: string }>({
      query: ({ decision_id, operatorSecret, ...body }) => ({
        url: `/api/v1/vision/reconciliation-decisions/${encodeURIComponent(decision_id)}/approve`,
        method: "POST",
        headers: { "X-Nexus-Operator-Secret": operatorSecret },
        body: { ...body, confirmation: "APPROVE_RECONCILIATION" },
      }),
      invalidatesTags: ["Reconciliation", "Canonical"],
    }),
    rejectDecision: builder.mutation<{ decision_id: string; decision_state: string }, { decision_id: string; operatorSecret: string }>({
      query: ({ decision_id, operatorSecret }) => ({
        url: `/api/v1/vision/reconciliation-decisions/${encodeURIComponent(decision_id)}/reject`,
        method: "POST",
        headers: { "X-Nexus-Operator-Secret": operatorSecret },
        body: { confirmation: "REJECT_RECONCILIATION" },
      }),
      invalidatesTags: ["Reconciliation"],
    }),
    reconcileOrphans: builder.mutation<Record<string, number>, { operatorSecret: string }>({
      query: ({ operatorSecret }) => ({
        url: "/api/v1/vision/storage/orphans/reconcile",
        method: "POST",
        headers: { "X-Nexus-Operator-Secret": operatorSecret },
      }),
      invalidatesTags: ["Orphan"],
    }),
  }),
});

export const {
  useGetCompetitionsQuery,
  useGetFixturesQuery,
  useGetImportItemsQuery,
  useGetReconciliationDecisionsQuery,
  useGetApplyOperationQuery,
  useGetStorageOrphansQuery,
  useImportDatasetMutation,
  useApplyImportMutation,
  useApproveDecisionMutation,
  useRejectDecisionMutation,
  useReconcileOrphansMutation,
} = visionApi;
