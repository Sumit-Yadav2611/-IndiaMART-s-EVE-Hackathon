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
        navy: {
          950: "#09182C",
          900: "#0F2744",
          800: "#17375E",
        },
        brand: {
          50: "#EFF6FF",
          100: "#DBEAFE",
          600: "#1D4ED8",
          700: "#1E40AF",
        },
      },
    },
  },
  plugins: [],
};
export default config;
