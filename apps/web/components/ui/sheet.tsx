"use client";

import type { ReactNode } from "react";
import { Dialog } from "radix-ui";
import { X } from "lucide-react";
import { Button } from "./button";

export function Sheet({ label, trigger, children }: {
  label: string;
  trigger: ReactNode;
  children: ReactNode;
}) {
  return (
    <Dialog.Root>
      <Dialog.Trigger asChild>{trigger}</Dialog.Trigger>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 z-40 bg-[#09090b]/65" />
        <Dialog.Content className="fixed inset-y-0 left-0 z-50 w-[min(22rem,100%)] overflow-y-auto border-r border-line bg-surface p-5 text-ink shadow-panel">
          <div className="mb-5 flex items-center justify-between gap-3">
            <Dialog.Title className="font-semibold">{label}</Dialog.Title>
            <Dialog.Close asChild>
              <Button variant="ghost" className="w-11 px-0" aria-label="Close navigation"><X aria-hidden /></Button>
            </Dialog.Close>
          </div>
          <Dialog.Description className="sr-only">Navigate RasaiScholar.</Dialog.Description>
          {children}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

export const SheetClose = Dialog.Close;
