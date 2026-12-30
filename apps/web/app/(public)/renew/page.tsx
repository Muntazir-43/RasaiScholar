"use client";

import { useEffect, useRef } from "react";
import { request, sessionContext } from "@/lib/private-api";

export default function Renew() {
  const started = useRef(false);
  useEffect(() => {
    if (started.current) return;
    started.current = true;
    request("renew",sessionContext(),{}).then(() => location.replace("/overview"))
      .catch(() => location.replace("/sign-in?expired=1"));
  }, []);
  return <main id="main-content" className="container-page py-12" role="status">Checking your session…</main>;
}
