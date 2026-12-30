import type { ComponentProps } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { Slot } from "radix-ui";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex min-h-11 max-w-full items-center justify-center gap-2 rounded-control px-4 py-2.5 text-center text-sm font-semibold transition-colors disabled:cursor-not-allowed disabled:border-line disabled:bg-canvas disabled:text-muted [&_svg]:size-4 [&_svg]:shrink-0",
  {
    variants: {
      variant: {
        default: "bg-primary text-on-primary hover:bg-primary-hover",
        outline: "border border-control bg-surface text-ink hover:bg-wash",
        ghost: "text-ink hover:bg-wash",
        mint: "bg-mint text-evergreen hover:bg-[#cdf6e2]",
        inverse: "border border-[#80a79a] text-[#f0fff8] hover:bg-white/10",
      },
    },
    defaultVariants: { variant: "default" },
  },
);

export function Button({
  className, variant, asChild = false, type, ...props
}: ComponentProps<"button"> & VariantProps<typeof buttonVariants> & { asChild?: boolean }) {
  const Component = asChild ? Slot.Root : "button";
  return (
    <Component data-slot="button" className={cn(buttonVariants({ variant }), className)}
      type={asChild ? undefined : (type ?? "button")} {...props} />
  );
}
