# Gestos (PWA no GitHub Pages)

1. Crie um repositório PÚBLICO novo (ex.: `gestos-web`). Pages grátis só funciona em repositório público.
   Estes arquivos não têm nada sensível.
2. Suba tudo, incluindo a pasta oculta `.github`:
   git init && git add -A && git commit -m "gestos pwa" && git branch -M main
   git remote add origin https://github.com/pdrboni/gestos-web.git && git push -u origin main
3. No GitHub: Settings > Pages > Source: **GitHub Actions**.
4. Aba Actions > "Publicar PWA" > Re-run (se já tiver rodado antes de ativar o Pages).
5. O endereço será https://pdrboni.github.io/gestos-web/
6. No iPhone: abra no Safari > Compartilhar > Adicionar à Tela de Início.
