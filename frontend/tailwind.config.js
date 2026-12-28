export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: { display: ["Redaction", "Georgia", "serif"] },
      colors: {
        cyber: {
          900: "rgba(6, 10, 31, 0.55)",
          800: "rgba(9, 14, 44, 0.46)",
          700: "rgba(255, 255, 255, 0.17)",
          600: "rgba(255, 255, 255, 0.24)",
          500: "#ffc27a"
        },
        cyan: { 100: "#f5f7ff", 200: "#f5f7ff", 300: "#ffc27a", 400: "#ffc27a", 500: "#ffc27a", 600: "#ffc27a", 700: "#ffb35c" },
        slate: { 300: "#dfe5f8", 400: "#c9d2f0", 500: "#b4bfe4" }
      },
      boxShadow: { glow: "inset 0 1px 0 rgba(255,255,255,0.3), 0 24px 60px -30px rgba(2,4,18,0.7)" }
    }
  },
  plugins: []
};
