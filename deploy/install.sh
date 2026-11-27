#!/bin/bash
# Установка сайта Екатерины Кузнецовой на сервер (nginx + бесплатный https).
# Запуск под root:  bash /opt/install-kuznetsova.sh
# Повторный запуск безопасен: уже сделанные шаги пропускаются.

D="${1:-kuznetsova.mikalab.online}"
REPO="https://github.com/jacksonjs30/kuznetsova-site.git"
WEB="/opt/kuznetsova-site"
CONF="/etc/nginx/sites-available/$D"

ok()   { echo "✅ $1"; }
warn() { echo "⚠️  $1"; }
stop() { echo "❌ $1"; exit 1; }

[ "$(id -u)" = 0 ] || stop "запусти под root"
command -v nginx >/dev/null || stop "nginx не найден на сервере"

echo "=== 1. Файлы сайта с GitHub"
command -v git >/dev/null || { apt-get update -qq >/dev/null 2>&1; apt-get install -y -qq git >/dev/null 2>&1; }
command -v git >/dev/null || stop "git не установлен и не поставился"
if [ -d "$WEB/.git" ]; then
  git -C "$WEB" pull -q --ff-only || stop "не получилось обновить $WEB из GitHub"
  ok "файлы обновлены в $WEB"
else
  git clone -q "$REPO" "$WEB" || stop "не получилось скачать $REPO (репозиторий должен быть публичным)"
  ok "файлы скачаны в $WEB"
fi
[ -f "$WEB/index.html" ] || stop "в $WEB нет index.html"
chmod -R a+rX "$WEB"

echo "=== 2. Команда для обновлений"
cat > /usr/local/bin/kuznetsova-update <<EOF
#!/bin/sh
git -C $WEB pull --ff-only && chmod -R a+rX $WEB && echo "✅ сайт $D обновлён"
EOF
chmod +x /usr/local/bin/kuznetsova-update
ok "команда kuznetsova-update готова"

echo "=== 3. Проверка поддомена"
IP=$(curl -4 -s --max-time 6 ifconfig.me)
DNSIP=$(getent ahostsv4 "$D" 2>/dev/null | awk '{print $1; exit}')
if [ -z "$DNSIP" ]; then
  echo "Поддомен ещё не виден в интернете."
  echo "Добавь в Namecheap → mikalab.online → Advanced DNS запись:"
  echo "   Type: A Record   Host: kuznetsova   Value: ${IP:-IP_СЕРВЕРА}   TTL: Automatic"
  stop "подожди 10-30 минут и запусти ещё раз: bash /opt/install-kuznetsova.sh"
fi
[ "$DNSIP" = "$IP" ] && ok "$D → $DNSIP (это этот сервер)" || warn "$D смотрит на $DNSIP, а сервер - $IP"

echo "=== 4. Сайт в nginx"
if [ -f "$CONF" ]; then
  ok "настройка nginx для $D уже есть, не трогаю"
else
  cat > "$CONF" <<NGX
server {
    listen 80;
    server_name $D;
    root $WEB;
    index index.html;
    location ~ /\.git { deny all; }
    location ^~ /deploy/ { deny all; }
    location ~* \.(jpg|jpeg|png|webp|svg)$ { expires 30d; add_header Cache-Control "public"; }
    location / { try_files \$uri \$uri/ =404; add_header Cache-Control "no-cache"; }
}
NGX
  ln -sf "$CONF" "/etc/nginx/sites-enabled/$D"
  if nginx -t >/dev/null 2>&1; then
    systemctl reload nginx
    ok "сайт добавлен в nginx: http://$D"
  else
    nginx -t
    rm -f "/etc/nginx/sites-enabled/$D" "$CONF"
    stop "nginx не принял настройку, я её удалил. Пришли этот вывод"
  fi
fi

echo "=== 5. HTTPS-сертификат"
if grep -q "ssl_certificate" "$CONF" 2>/dev/null; then
  ok "сертификат уже есть"
else
  command -v certbot >/dev/null || { apt-get update -qq >/dev/null 2>&1; apt-get install -y -qq certbot python3-certbot-nginx >/dev/null 2>&1; }
  command -v certbot >/dev/null || stop "certbot не установлен и не поставился (http-версия уже работает: http://$D)"
  # своё имя сертификата и тип ключа: чтобы certbot не трогал сертификат для IP сервера
  ARGS="--non-interactive --agree-tos --keep-until-expiring --redirect --cert-name $D --key-type ecdsa"
  certbot --nginx -d "$D" $ARGS >/tmp/kuznetsova-certbot.log 2>&1 || \
  certbot --nginx -d "$D" $ARGS --register-unsafely-without-email >>/tmp/kuznetsova-certbot.log 2>&1 || \
  { tail -15 /tmp/kuznetsova-certbot.log; stop "сертификат не выдался, пришли этот вывод (http-версия уже работает: http://$D)"; }
  ok "сертификат выдан, продлевается автоматически"
fi

echo "=== 6. Проверка"
sleep 1
R=$(curl -s -o /dev/null --max-time 10 -w '%{http_code}' "https://$D/")
[ "$R" = 200 ] && ok "https://$D/ → $R" || warn "https://$D/ → $R (нужно 200). Пришли весь вывод"
for s in mikalab.online grid.mikalab.online mikaagency.com.ua; do echo "   $s → $(curl -s -o /dev/null --max-time 8 -w '%{http_code}' https://$s)"; done
echo
ok "ГОТОВО! Сайт: https://$D"
echo "Обновлять потом одной командой: kuznetsova-update"
