"use client";

import { useEffect, useState } from "react";
import { usePathname } from "next/navigation";
import Link from "next/link";
import { Menu } from "lucide-react";
import { Brand } from "./brand";
import { ThemeSwitch } from "./theme-switch";
import { Button } from "./ui/button";
import { Sheet, SheetClose } from "./ui/sheet";

const links = [
  { label: "How it works", href: "/#how-it-works" },
  { label: "Features", href: "/#features" },
  { label: "Destinations", href: "/#destinations" },
  { label: "Workspace", href: "/overview" },
];

export function PublicNavigation() {
  const pathname = usePathname();
  const [active, setActive] = useState("");
  useEffect(() => {
    if (pathname !== "/") return;
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        const href = "/#" + entry.target.id;
        setActive(previous => entry.isIntersecting ? href : previous === href ? "" : previous);
      }
    }, { rootMargin: "-15% 0px -65%" });
    document.querySelectorAll(".landing section[id]").forEach(section => observer.observe(section));
    return () => observer.disconnect();
  }, [pathname]);

  return (
    <header className="public-nav border-b border-line bg-surface">
      <div className="container-page flex min-h-[74px] items-center justify-between gap-2">
        <Brand />
        <nav aria-label="Main navigation" className="hidden items-center gap-4 min-[920px]:flex lg:gap-8">
          {links.map(({label,href}) => <Link key={href} href={href} aria-current={pathname === "/" && active === href ? "location" : undefined} className="inline-flex min-h-11 items-center text-sm font-medium text-muted hover:text-accent">{label}</Link>)}
        </nav>
        <div className="flex items-center gap-1.5 sm:gap-2">
          <ThemeSwitch />
          <Button variant="ghost" asChild className="hidden sm:inline-flex"><Link href="/sign-in">Sign in</Link></Button>
          <Button asChild className="hidden px-2.5 min-[370px]:inline-flex sm:px-4"><Link href="/get-started">Get started</Link></Button>
          <div className="min-[920px]:hidden">
            <Sheet label="Site navigation" trigger={<Button variant="ghost" className="w-11 px-0" aria-label="Open site menu"><Menu aria-hidden /></Button>}>
              <nav aria-label="Mobile site navigation" className="grid gap-2">
                {links.map(({label,href}) => <SheetClose asChild key={href}><Link href={href} className="flex min-h-11 items-center rounded-control px-3 font-medium hover:bg-wash">{label}</Link></SheetClose>)}
                <div className="mt-2 grid grid-cols-2 gap-2 border-t border-line pt-4">
                  <SheetClose asChild><Button asChild variant="outline"><Link href="/sign-in">Sign in</Link></Button></SheetClose>
                  <SheetClose asChild><Button asChild><Link href="/get-started">Get started</Link></Button></SheetClose>
                </div>
              </nav>
            </Sheet>
          </div>
        </div>
      </div>
    </header>
  );
}
