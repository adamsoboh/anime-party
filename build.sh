#!/bin/sh
# Builds the site into public/ from the flat files in this repo.
# Used by Vercel (see vercel.json) and by GitLab Pages (.gitlab-ci.yml).
set -e
rm -rf public
mkdir -p public/assets public/data public/images
cp index.html 404.html public/
cp engine.js games.js style.css account.js config.js public/assets/
cp vendor/supabase.js public/assets/supabase.js
cp account.css account-page.js avatars.js public/assets/
mkdir -p public/account public/privacy && cp account/index.html public/account/ && cp privacy/index.html public/privacy/
for g in anime naruto onepiece lol pokemon; do
  case $g in
    anime) f="family=Bangers\&family=Nunito:wght@600;700;800;900" ;;
    naruto) f="family=Kaushan+Script\&family=Nunito:wght@600;700;800;900" ;;
    onepiece) f="family=Pirata+One\&family=Nunito:wght@600;700;800;900" ;;
    lol) f="family=Cinzel:wght@700;900" ;;
    pokemon) f="family=Press+Start+2P\&family=Nunito:wght@600;700;800;900" ;;
  esac
  mkdir -p public/$g
  sed -e "s/__GAME__/$g/g" -e "s|__FONT__|$f|" page.html > public/$g/index.html
  if [ -f sched-$g.js ]; then cat data-$g.js sched-$g.js > public/data/$g.js; else cp data-$g.js public/data/$g.js; fi
done
if [ -d images ]; then cp -r images/. public/images/; fi
echo "Built Anime Party into public/"
