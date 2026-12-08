import { Provider } from "react-redux";
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { store } from "../../app/store";
import { VisionDataWorkspace } from "./VisionDataWorkspace";

vi.mock("../../shared/api/visionApi", async () => {
  const actual = await vi.importActual<typeof import("../../shared/api/visionApi")>("../../shared/api/visionApi");
  return {
    ...actual,
    useGetCompetitionsQuery: () => ({ data: [], isLoading: false }),
    useGetFixturesQuery: () => ({ data: [], isLoading: false }),
    useImportDatasetMutation: () => [vi.fn()],
    useApplyImportMutation: () => [vi.fn()],
  };
});

describe("VisionDataWorkspace", () => {
  it("renders import and canonical sections", () => {
    render(<Provider store={store}><VisionDataWorkspace /></Provider>);
    expect(screen.getByRole("heading", { name: "BLVCVision Data Workspace" })).toBeInTheDocument();
    expect(screen.getByLabelText("Select JSON or CSV basketball data")).toBeInTheDocument();
  });
});
