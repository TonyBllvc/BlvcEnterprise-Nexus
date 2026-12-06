import { Provider } from "react-redux";
import { render,screen } from "@testing-library/react";
import { describe,it,expect,vi } from "vitest";
import { store } from "../../app/store";
import { VisionHome } from "./VisionHome";

vi.mock("../../shared/api/platformApi",async()=>{
  const actual=await vi.importActual<typeof import("../../shared/api/platformApi")>("../../shared/api/platformApi");
  return {
    ...actual,
    useGetSoulsQuery:()=>({data:[{id:"blvc-vision",name:"BLVCVision",status:"active",engine:"CourtVision",domain:"Basketball analytics"}],isLoading:false,isError:false}),
  };
});

describe("VisionHome",()=>{
  it("renders the active BLVCVision surface",()=>{
    render(<Provider store={store}><VisionHome/></Provider>);
    expect(screen.getByText(/Active Product/i)).toBeInTheDocument();
  });
});
