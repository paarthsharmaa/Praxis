import { createBrowserRouter, Navigate, RouterProvider } from "react-router";
import { AppShell } from "./components/layout/AppShell";
import { DatasetTab } from "./pages/DatasetTab";
import { MethodologyTab } from "./pages/MethodologyTab";
import { NotFound } from "./pages/NotFound";
import { OverviewTab } from "./pages/OverviewTab";
import { ProjectPage } from "./pages/ProjectPage";

const router = createBrowserRouter([
  {
    element: <AppShell />,
    children: [
      { index: true, element: <Navigate to="/projects/titanic" replace /> },
      {
        path: "projects/:projectId",
        element: <ProjectPage />,
        children: [
          { index: true, element: <OverviewTab /> },
          { path: "dataset", element: <DatasetTab /> },
          { path: "methodology", element: <MethodologyTab /> },
        ],
      },
      { path: "*", element: <NotFound /> },
    ],
  },
]);

export function App() {
  return <RouterProvider router={router} />;
}
