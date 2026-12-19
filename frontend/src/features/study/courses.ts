import { mlSubject, neuralSubject } from "../guides/links";
export const courses = [
  {
    id: "stats",
    storage: "statistics-lesson",
    tab: "Statistics",
    title: "Statistics",
    subject: "Statistics",
  },
  { id: "ml", storage: "ml-lesson", tab: "ML", title: "Data science & ML", subject: mlSubject },
  {
    id: "nn",
    storage: "nn-lesson",
    tab: "Neural nets",
    title: "Neural networks",
    subject: neuralSubject,
  },
] as const;
export type Course = { id: string; tab: string; storage: string; title: string; subject: string };
export function subjectCourse(subject: string): Course {
  return (
    courses.find((c) => c.subject === subject) ?? {
      subject,
      title: subject,
      storage: "lesson-" + subject,
      tab: "course/" + subject,
      id: subject,
    }
  );
}
export function courseForTab(tab: string) {
  return tab.startsWith("course/")
    ? subjectCourse(tab.slice(7))
    : courses.find((c) => c.tab === tab);
}

export const courseFor = (skill?: string) => courses.find((c) => skill?.startsWith(c.id + "."));
export const linkedCourse = (url: URL) =>
  !url.hash ? courses.find((c) => c.id === url.searchParams.get("course")) : undefined;
