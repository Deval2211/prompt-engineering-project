import * as React from "react";

import { cn } from "../../lib/utils";

export const Input = React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        "w-full rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-pearl",
        "placeholder:text-slate focus:border-gold/60 focus:outline-none",
        className
      )}
      {...props}
    />
  )
);
Input.displayName = "Input";
