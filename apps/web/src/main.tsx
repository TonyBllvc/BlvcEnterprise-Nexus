import React from "react";
import ReactDOM from "react-dom/client";
import { Provider } from "react-redux";
import { RouterProvider,createRouter } from "@tanstack/react-router";
import { routeTree } from "./routeTree";
import { store } from "./app/store";
import "./theme/tokens.css";
const router=createRouter({routeTree});
declare module "@tanstack/react-router" { interface Register { router:typeof router } }
ReactDOM.createRoot(document.getElementById("root")!).render(<React.StrictMode><Provider store={store}><RouterProvider router={router}/></Provider></React.StrictMode>);
