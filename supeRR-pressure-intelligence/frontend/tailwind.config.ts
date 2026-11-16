import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "var(--background)",
        foreground: "var(--foreground)",
        rr: {
          pink: "#E83A82",
          pinkLight: "#FF5E9E",
          pinkDark: "#C2185B",
          blue: "#255394",
          blueLight: "#3B76C4",
          gold: "#E0AA3E",
          navy: "#0A1128",
          card: "#0F1A36",
          cardBorder: "#1E2C52",
          accent: "#00F0FF"
        }
      },
    },
  },
  plugins: [],
};
export default config;
