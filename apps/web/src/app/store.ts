import { configureStore } from "@reduxjs/toolkit";
import { platformApi } from "../shared/api/platformApi";
import { visionApi } from "../shared/api/visionApi";
export const store=configureStore({
  reducer:{[platformApi.reducerPath]:platformApi.reducer,[visionApi.reducerPath]:visionApi.reducer},
  middleware:(getDefaultMiddleware)=>getDefaultMiddleware().concat(platformApi.middleware,visionApi.middleware),
});
