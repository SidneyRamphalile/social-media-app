const defaultTheme = require('tailwindcss/defaultTheme')

module.exports = {
  // JIT generates only the classes the templates use (a few KB instead of ~3.8 MB),
  // and enables arbitrary values like max-h-[36rem] plus every variant (focus-visible:, disabled:, ...).
  mode: 'jit',
  // One level deep so the glob never wanders into node_modules.
  purge: ['./*/templates/**/*.html'],
  darkMode: false, // or 'media' or 'class'
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', ...defaultTheme.fontFamily.sans],
      },
    },
  },
  variants: {
    extend: {},
  },
  plugins: [],
}
