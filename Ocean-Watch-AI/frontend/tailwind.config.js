/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ocean: { 950: '#06131f', 900: '#0a1f33', 800: '#0f2f4a', 700: '#164766' },
        teal: { accent: '#14b8a6', glow: '#2dd4bf' }
      },
      boxShadow: { panel: '0 4px 24px rgba(0,0,0,0.25)' }
    },
  },
  plugins: [],
}
