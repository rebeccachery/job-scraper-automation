import { formatDate, getSnapshot, stripHtml, type Job } from "@/app/lib/snapshot";

const SOURCE_STYLES: Record<string, string> = {
  greenhouse: "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-300",
  lever: "bg-indigo-100 text-indigo-800 dark:bg-indigo-900/40 dark:text-indigo-300",
};

function SourceBadge({ source }: { source: string }) {
  const style =
    SOURCE_STYLES[source] ?? "bg-neutral-100 text-neutral-700 dark:bg-neutral-800 dark:text-neutral-300";
  return (
    <span className={`rounded-full px-2 py-0.5 text-xs font-medium capitalize ${style}`}>
      {source || "unknown"}
    </span>
  );
}

function JobCard({ job }: { job: Job }) {
  return (
    <li className="rounded-lg border border-neutral-200 p-4 transition-colors hover:border-neutral-400 dark:border-neutral-800 dark:hover:border-neutral-600">
      <div className="flex items-start justify-between gap-3">
        <a
          href={job.URL || undefined}
          target="_blank"
          rel="noreferrer"
          className="font-semibold leading-snug hover:underline"
        >
          {job["Job Title"]}
        </a>
        <SourceBadge source={job.Source} />
      </div>
      <p className="mt-1 text-sm text-neutral-600 dark:text-neutral-400">
        {job.Company} · {job.Location}
      </p>
      {job["Job Description"] && (
        <p className="mt-2 text-sm text-neutral-500 dark:text-neutral-500">
          {stripHtml(job["Job Description"])}
        </p>
      )}
    </li>
  );
}

export default function DashboardPage() {
  const snapshot = getSnapshot();
  const { jobs } = snapshot;

  return (
    <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-8 px-6 py-12">
      <header className="flex flex-col gap-2">
        <h1 className="text-2xl font-bold tracking-tight">Role Radar</h1>
        <p className="text-sm text-neutral-600 dark:text-neutral-400">
          Open roles across {snapshot.companies.length} companies
          {snapshot.job_title ? ` matching “${snapshot.job_title}”` : ""}, refreshed daily by a
          scheduled GitHub Action that pulls Greenhouse and Lever&apos;s public job-board APIs — no
          scraping, no database, just a cron job and a committed JSON snapshot.
        </p>
        <p className="text-xs text-neutral-500 dark:text-neutral-500">
          {jobs.length} open roles · last updated {formatDate(snapshot.generated_at)}
        </p>
      </header>

      <main className="flex-1">
        {jobs.length === 0 ? (
          <p className="rounded-lg border border-dashed border-neutral-300 p-8 text-center text-sm text-neutral-500 dark:border-neutral-700">
            No matching postings right now — check back after the next scheduled run.
          </p>
        ) : (
          <ul className="flex flex-col gap-3">
            {jobs.map((job, i) => (
              <JobCard key={`${job.Company}-${job["Job Title"]}-${i}`} job={job} />
            ))}
          </ul>
        )}
      </main>

      <footer className="border-t border-neutral-200 pt-4 text-xs text-neutral-500 dark:border-neutral-800">
        <a
          href="https://github.com/rebeccachery/job-scraper-automation"
          target="_blank"
          rel="noreferrer"
          className="hover:underline"
        >
          github.com/rebeccachery/job-scraper-automation
        </a>
      </footer>
    </div>
  );
}
