import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "./client";
import type { ProjectId } from "./types";

export const PROJECT_IDS: readonly ProjectId[] = ["titanic", "iris", "movies"];

export function isProjectId(value: string | undefined): value is ProjectId {
  return PROJECT_IDS.includes(value as ProjectId);
}

export function useProjects() {
  return useQuery({ queryKey: ["projects"], queryFn: api.projects, staleTime: Infinity });
}

export function useProject(id: ProjectId) {
  return useQuery({
    queryKey: ["project", id],
    queryFn: () => api.project(id),
    // Training results only change when the user retrains.
    staleTime: Infinity,
  });
}

export function useRetrain(id: ProjectId) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: () => api.retrain(id),
    onSuccess: (project) => {
      // The server clears every cached run, so the other projects refetch when next opened.
      client.setQueryData(["project", id], project);
      void client.invalidateQueries({
        queryKey: ["project"],
        predicate: (query) => query.queryKey[1] !== id,
        refetchType: "none",
      });
    },
  });
}

export function usePredict(id: ProjectId) {
  return useMutation({
    mutationKey: ["predict", id],
    mutationFn: (values: Record<string, string>) => api.predict(id, values),
  });
}
