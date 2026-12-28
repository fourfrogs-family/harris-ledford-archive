// Rebuild (from the repo root): npx tailwindcss@3.4.17 -c tools/tailwind-wheel.config.js -i tools/tailwind-in.css -o vendor/tailwind-wheel.css --minify
module.exports = Object.assign({
      theme: {
        extend: {
          colors: {
            parchment: '#f8f5ee',
            paper: '#FFFFFF',
            ink: '#2a1a2c',
            muted: '#4a4250',
            hairline: '#e4dccf',
            harris: '#B5532A',
            lunsford: '#2A7F86',
            ledford: '#6B4E9B',
            gibson: '#C29A2B',
          },
          fontFamily: {
            serif: ['"Playfair Display"', 'Georgia', 'serif'],
            sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
          }
        }
      }
    }, {content: ['wheel.html', 'brand.js']});
