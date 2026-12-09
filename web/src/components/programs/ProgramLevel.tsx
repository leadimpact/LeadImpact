"use client";

import { createContext, useContext, useState, type ReactNode } from "react";
import type { LevelId } from "@/content/programs";

type LevelState = [LevelId, (level: LevelId) => void];

const ProgramLevelContext = createContext<LevelState | null>(null);

/** The level chosen on a program page, shared by the level pickers (hero and phone) and the Courses section. */
export function ProgramLevelProvider({ levels, children }: { levels: LevelId[]; children: ReactNode }) {
  const state = useState<LevelId>(levels.includes("bachelor") ? "bachelor" : levels[0]);
  return <ProgramLevelContext.Provider value={state}>{children}</ProgramLevelContext.Provider>;
}

export function useProgramLevel(): LevelState {
  const state = useContext(ProgramLevelContext);
  if (!state) throw new Error("useProgramLevel must be used inside ProgramLevelProvider");
  return state;
}
