import { Outlet,createRootRoute,createRoute } from "@tanstack/react-router";
import { Shell } from "./platform/shell/Shell";
import { VisionHome } from "./souls/vision/VisionHome";
import { ComingSoon } from "./platform/souls/ComingSoon";
const root=createRootRoute({component:()=> <Shell><Outlet/></Shell>});
const index=createRoute({getParentRoute:()=>root,path:"/",component:VisionHome});
const vision=createRoute({getParentRoute:()=>root,path:"/vision",component:VisionHome});
const coming=createRoute({getParentRoute:()=>root,path:"/$soul",component:ComingSoon});
export const routeTree=root.addChildren([index,vision,coming]);
