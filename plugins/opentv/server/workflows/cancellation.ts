import type { WorkflowJob } from '../../shared/types.ts';

export function isJobDispatched(job?: WorkflowJob): boolean {
  return Boolean(job?.dispatched || job?.videoDispatch || job?.videoTask);
}

export function recordCancelledDispatched(
  map: Map<string, Set<string>>,
  job: WorkflowJob,
): void {
  if (job.kind === 'workflow' || !job.workflowJobId || !isJobDispatched(job)) return;
  const set = map.get(job.workflowJobId) ?? new Set<string>();
  set.add(job.id);
  map.set(job.workflowJobId, set);
}

export function summarizeWorkflowCancellation(
  workflowChildren: WorkflowJob[],
  evictedCancelledDispatchedIds?: ReadonlySet<string>,
) {
  const activeChildren = workflowChildren.filter(child => !child.finishedAt);
  const activeDispatched = activeChildren.filter(isJobDispatched);
  const cancelledDispatched = workflowChildren.filter(
    child => child.status === 'cancelled' && isJobDispatched(child),
  );
  const cancelledIds = new Set<string>(evictedCancelledDispatchedIds);
  for (const child of cancelledDispatched) cancelledIds.add(child.id);
  const stoppedDispatched = new Set([
    ...activeDispatched.map(child => child.id),
    ...cancelledIds,
  ]).size;
  const queuedChildren = activeChildren.filter(
    child => child.status === 'queued' && !isJobDispatched(child),
  );
  const video =
    activeDispatched.find(child => child.videoTask) ??
    activeDispatched.find(child => child.videoDispatch) ??
    activeDispatched[0] ??
    cancelledDispatched.find(child => child.videoTask) ??
    cancelledDispatched.find(child => child.videoDispatch) ??
    cancelledDispatched[0];
  return {
    activeChildren,
    cancelledQueued: queuedChildren.length,
    stoppedDispatched,
    video,
  };
}
