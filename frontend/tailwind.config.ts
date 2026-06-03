import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0b0f1a",
        night: "#141a2d",
        champagne: "#f3e4b3",
        gold: "#d7b36a",
        rose: "#3b1820",
        ocean: "#0a3d3a",
        pearl: "#f7f2ea",
        slate: "#c2c9d6"
      },
      fontFamily: {
        display: ["var(--font-display)", "serif"],
        body: ["var(--font-body)", "sans-serif"]
      },
      boxShadow: {
        glow: "0 0 40px rgba(215, 179, 106, 0.25)"
      }
    }
  },
  plugins: []
};

export default config;
