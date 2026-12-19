import { createContext } from "react";
import type { Session, Step } from "./api.ts";

export interface ActiveStudy {
  session: Session;
  submit: (latex: string) => Promise<Step>;
}
export const StudyContext = createContext<ActiveStudy | null>(null);
