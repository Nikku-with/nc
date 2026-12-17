/** @type {import('tailwindcss').Config} */
export default {
  content: ['./frontend/index.html', './frontend/src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#080f11',
        panel: '#101a1d',
        ice: '#83eaf4',
      },
    },
  },
  plugins: [],
};
