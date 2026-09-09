# -*- coding: utf-8 -*-
"""Asynchronous Background Job and Task Manager for non-blocking UI interactions."""
import uuid
import time
import threading
from enum import Enum
from dataclasses import dataclass, field
from typing import Callable, Optional, Dict, Any, List
from concurrent.futures import ThreadPoolExecutor

from stardew_mod_intel.core.logging import get_logger

logger = get_logger("service.jobs")

class JobStatus(str, Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

@dataclass
class JobProgress:
    job_id: str
    name: str
    status: JobStatus = JobStatus.QUEUED
    progress_ratio: float = 0.0  # 0.0 to 1.0
    current_step: int = 0
    total_steps: int = 1
    message: str = "Queued..."
    result: Any = None
    error: Optional[str] = None
    cancelled: bool = False
    started_at: Optional[float] = None
    finished_at: Optional[float] = None

class JobManager:
    """Coordinates asynchronous background tasks with progress event callbacks for the Desktop GUI."""

    def __init__(self, max_workers: int = 4):
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="ModIntelWorker")
        self._jobs: Dict[str, JobProgress] = {}
        self._subscribers: Dict[str, List[Callable[[JobProgress], None]]] = {}
        self._lock = threading.Lock()

    def submit_job(
        self,
        name: str,
        task_fn: Callable[..., Any],
        total_steps: int = 100,
        *args,
        **kwargs
    ) -> str:
        """Submit a task to execute asynchronously in the background."""
        job_id = f"JOB-{uuid.uuid4().hex[:8].upper()}"
        progress = JobProgress(
            job_id=job_id,
            name=name,
            total_steps=total_steps,
            started_at=time.time()
        )
        with self._lock:
            self._jobs[job_id] = progress
            self._subscribers[job_id] = []

        self._executor.submit(self._run_job, job_id, task_fn, *args, **kwargs)
        logger.info(f"Submitted background job '{name}' ({job_id}).")
        return job_id

    def _run_job(self, job_id: str, task_fn: Callable[..., Any], *args, **kwargs) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.status = JobStatus.RUNNING
            job.message = "Running..."
        self._notify(job_id)

        # Cancellation helper
        def is_cancelled() -> bool:
            with self._lock:
                return self._jobs.get(job_id, JobProgress(job_id, "")).cancelled

        # Progress updater helper
        def update_progress(current: int, total: int, msg: str) -> None:
            with self._lock:
                j = self._jobs.get(job_id)
                if j and not j.cancelled:
                    j.current_step = current
                    j.total_steps = total
                    j.progress_ratio = max(0.0, min(1.0, current / max(1, total)))
                    j.message = msg
            self._notify(job_id)

        try:
            res = task_fn(update_progress=update_progress, is_cancelled=is_cancelled, *args, **kwargs)
            with self._lock:
                job = self._jobs.get(job_id)
                if job:
                    if job.cancelled:
                        job.status = JobStatus.CANCELLED
                        job.message = "Cancelled by user."
                    else:
                        job.status = JobStatus.COMPLETED
                        job.progress_ratio = 1.0
                        job.message = "Completed successfully."
                        job.result = res
                    job.finished_at = time.time()
        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            with self._lock:
                job = self._jobs.get(job_id)
                if job:
                    job.status = JobStatus.FAILED
                    job.error = str(e)
                    job.message = f"Failed: {e}"
                    job.finished_at = time.time()
        finally:
            self._notify(job_id)

    def cancel_job(self, job_id: str) -> bool:
        """Request graceful cancellation of a running background job."""
        with self._lock:
            job = self._jobs.get(job_id)
            if job and job.status in (JobStatus.QUEUED, JobStatus.RUNNING):
                job.cancelled = True
                job.message = "Cancellation requested..."
                logger.info(f"Cancellation requested for job {job_id}.")
                return True
        return False

    def get_progress(self, job_id: str) -> Optional[JobProgress]:
        with self._lock:
            return self._jobs.get(job_id)

    def subscribe(self, job_id: str, callback: Callable[[JobProgress], None]) -> None:
        with self._lock:
            if job_id in self._subscribers:
                self._subscribers[job_id].append(callback)

    def _notify(self, job_id: str) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            callbacks = list(self._subscribers.get(job_id, []))
        if job:
            for cb in callbacks:
                try:
                    cb(job)
                except Exception as e:
                    logger.warning(f"Error in job subscriber callback: {e}")

    def shutdown(self) -> None:
        self._executor.shutdown(wait=False)
