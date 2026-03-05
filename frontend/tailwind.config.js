/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Your strict palette
        'desert-coral': "#E48F80",
        'desert-peach': "#E6A381",
        'desert-apricot': "#E7B785",
        'desert-gold': "#E8C48A",
        'desert-sand': "#E7D08F",
        
        // Derived semantic colors for depth
        'earth-dark': "#433422", // Deep brown for text contrast
        'earth-muted': "#7c6a5a",
      },
      boxShadow: {
        'soft': '0 10px 25px -5px rgba(228, 143, 128, 0.2), 0 8px 10px -6px rgba(228, 143, 128, 0.2)',
        'inner-soft': 'inset 0 2px 4px 0 rgba(0, 0, 0, 0.05)',
      }
    },
  },
  plugins: [],
}
