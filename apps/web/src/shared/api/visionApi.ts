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
  quarantine: Array<{ pointer: string; message: string }>;
};

export const visionApi = createApi({
  reducerPath: "visionApi",
  baseQuery: fetchBaseQuery({ baseUrl }),
  tagTypes: ["Canonical", "Import"],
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
    applyImport: builder.mutation<{ dataset_id: string; state: string }, { dataset_id: string; confirmation: "APPLY_CANONICAL"; operatorSecret: string }>({
      query: ({ operatorSecret, ...body }) => ({
        url: "/api/v1/vision/apply",
        method: "POST",
        headers: { "X-Nexus-Operator-Secret": operatorSecret },
        body,
      }),
      invalidatesTags: ["Canonical", "Import"],
    }),
  }),
});

export const {
  useGetCompetitionsQuery,
  useGetFixturesQuery,
  useImportDatasetMutation,
  useApplyImportMutation,
} = visionApi;
