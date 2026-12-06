import { createApi,fetchBaseQuery } from "@reduxjs/toolkit/query/react";
export type SoulManifest={id:string;name:string;status:"active"|"coming_soon"|"reserved";engine?:string;domain:string};
export type NotificationAudioSettings={enabled:boolean;volume:number;asset:string|null};
const baseUrl=import.meta.env.VITE_API_BASE_URL?.replace(/\/$/,"")??"http://127.0.0.1:18000";
export const platformApi=createApi({
  reducerPath:"platformApi",
  baseQuery:fetchBaseQuery({baseUrl}),
  endpoints:(builder)=>({
    getSouls:builder.query<SoulManifest[],void>({query:()=>"/api/v1/platform/souls"}),
    getLiveness:builder.query<{status:string},void>({query:()=>"/health/live"}),
    getOverallReadiness:builder.query<Record<string,string>,void>({query:()=>"/health/ready"}),
    getNotificationAudio:builder.query<Record<string,NotificationAudioSettings>,void>({query:()=>"/api/v1/platform/notification-audio"}),
  }),
});
export const {useGetSoulsQuery,useGetLivenessQuery,useGetOverallReadinessQuery,useGetNotificationAudioQuery}=platformApi;
