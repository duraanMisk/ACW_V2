/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#3b82f6',   // Blue
        success: '#10b981',   // Green
        warning: '#f59e0b',   // Amber
        danger: '#ef4444',    // Red
        neutral: '#6b7280',   // Gray
      },
    },
  },
  plugins: [],
}
