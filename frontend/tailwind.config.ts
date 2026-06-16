import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        dark: "#0d0d0d",
        surface: "#161616",
        border: "#2a2a2a",
        accent: "#3b82f6",
      },
    },
  },
  plugins: [],
};

export default config;
