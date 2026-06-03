import * as React from "react";

import { cn } from "../../lib/utils";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost";
}

export function Button({ className, variant = "primary", ...props }: ButtonProps) {
  const variantClasses = {
    primary: "bg-gold text-ink hover:bg-champagne",
    secondary: "bg-white/10 text-pearl hover:bg-white/20",
    ghost: "bg-transparent text-pearl hover:bg-white/10"
  };

  return (
    <button
      className={cn(
        "inline-flex items-center justify-center rounded-full px-4 py-2 text-sm font-semibold transition",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-gold/80",
        variantClasses[variant],
        className
      )}
      {...props}
    />
  );
}
