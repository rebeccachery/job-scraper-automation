import snapshotData from "@/public/jobs.json";

export type Job = {
  "Job Title": string;
  Company: string;
  Location: string;
  "Posted Date": string;
  Experience: string;
  "Job Description": string;
  Source: string;
  URL: string;
};

export type Snapshot = {
  generated_at: string;
  job_title: string | null;
  job_location: string | null;
  companies: string[];
  jobs: Job[];
};

export function getSnapshot(): Snapshot {
  return snapshotData as Snapshot;
}

/** Strips HTML tags and decodes a handful of common entities for plain-text display. */
export function stripHtml(html: string, maxLength = 220): string {
  const text = html
    .replace(/<[^>]*>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&#39;/g, "'")
    .replace(/&quot;/g, '"')
    .replace(/\s+/g, " ")
    .trim();

  if (text.length <= maxLength) return text;
  return `${text.slice(0, maxLength).trimEnd()}…`;
}

export function formatDate(iso: string): string {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(iso));
}
