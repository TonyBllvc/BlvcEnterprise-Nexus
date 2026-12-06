import { configureStore } from "@reduxjs/toolkit";
import { platformApi } from "../shared/api/platformApi";
export const store=configureStore({
  reducer:{[platformApi.reducerPath]:platformApi.reducer},
  middleware:(getDefaultMiddleware)=>getDefaultMiddleware().concat(platformApi.middleware),
});
