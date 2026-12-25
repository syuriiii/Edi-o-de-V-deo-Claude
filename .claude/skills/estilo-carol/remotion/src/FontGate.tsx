import React, { useEffect, useState } from "react";
import { continueRender, delayRender } from "remotion";
import { fontsReady } from "./fonts";
// Text layout uses canvas metrics, so nothing may render before the fonts are in.
export const FontGate: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [handle] = useState(() => delayRender("fonts"));
  const [ok, setOk] = useState(false);
  useEffect(() => { fontsReady.then(() => document.fonts.ready).then(() => { setOk(true); continueRender(handle); }); }, [handle]);
  return ok ? <>{children}</> : null;
};
