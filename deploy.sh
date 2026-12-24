#!/bin/bash
# deploy.sh: puts the front page, the app (/app/) and the Mac download together in wapas-site/, then puts it live at https://wapas-app.vercel.app
# "deploy.sh build" only puts it together, for a local look.
set -e; cd "$(dirname "$0")"; mkdir -p wapas-site/img wapas-site/download wapas-site/.vercel
[ -f .vercel/project.json ] && cp .vercel/project.json wapas-site/.vercel/ || true
cp landing/{index.html,site.css,site.js,sw.js} wapas-site/; rsync -a --exclude .DS_Store landing/img/ wapas-site/img/; rsync -a --exclude .DS_Store app/ wapas-site/app/; if [ -f mac/out/Wapas.dmg ]; then cp mac/out/Wapas.dmg wapas-site/download/; fi
cat > wapas-site/vercel.json <<'J'
{"trailingSlash":true,"headers":[{"source":"/(.*)","headers":[{"key":"X-Content-Type-Options","value":"nosniff"},{"key":"Referrer-Policy","value":"strict-origin-when-cross-origin"},{"key":"Permissions-Policy","value":"camera=(self), microphone=(), geolocation=()"}]},{"source":"/sw.js","headers":[{"key":"Cache-Control","value":"no-cache"}]},{"source":"/app/sw.js","headers":[{"key":"Cache-Control","value":"no-cache"}]}]}
J
[ "$1" = build ] && { echo built; exit; }
cd wapas-site; vercel deploy --prod --yes
