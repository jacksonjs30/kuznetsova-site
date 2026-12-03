#!/bin/bash
# Перенос сайта Екатерины Кузнецовой на новый домен (по умолчанию psykate.com.ua).
# Старый адрес kuznetsova.mikalab.online будет навсегда (301) перенаправлять на новый.
# Запуск под root:  bash /opt/new-domain.sh
# Повторный запуск безопасен: уже сделанные шаги пропускаются.

NEW="${1:-psykate.com.ua}"
OLD="kuznetsova.mikalab.online"
WEB="/opt/kuznetsova-site"
CONF="/etc/nginx/sites-available/$NEW"
OLDCONF="/etc/nginx/sites-available/$OLD"

ok()   { echo "✅ $1"; }
warn() { echo "⚠️  $1"; }
stop() { echo "❌ $1"; exit 1; }

[ "$(id -u)" = 0 ] || stop "запусти под root"
command -v nginx >/dev/null || stop "nginx не найден на сервере"

echo "=== 1. Проверка домена"
IP=$(curl -4 -s --max-time 6 ifconfig.me)
A1=$(getent ahostsv4 "$NEW" 2>/dev/null | awk '{print $1; exit}')
A2=$(getent ahostsv4 "www.$NEW" 2>/dev/null | awk '{print $1; exit}')
if [ -z "$IP" ] || [ "$A1" != "$IP" ] || [ "$A2" != "$IP" ]; then
  echo "Домен ещё не смотрит на этот сервер:"
  echo "   $NEW → ${A1:-не найден}"
  echo "   www.$NEW → ${A2:-не найден}"
  echo "В панели, где куплен домен, добавь две DNS-записи:"
  echo "   Тип: A   Имя: @     Значение: ${IP:-IP_СЕРВЕРА}"
  echo "   Тип: A   Имя: www   Значение: ${IP:-IP_СЕРВЕРА}"
  stop "подожди 15-60 минут (новый домен может появиться и через несколько часов) и запусти ещё раз: bash /opt/new-domain.sh"
fi
ok "$NEW и www.$NEW → $IP (это этот сервер)"

echo "=== 2. Файлы сайта с GitHub"
[ -d "$WEB/.git" ] || stop "не найдена папка сайта $WEB"
git -C "$WEB" pull -q --ff-only || stop "не получилось обновить $WEB из GitHub"
chmod -R a+rX "$WEB"
ok "файлы обновлены (ссылки внутри сайта уже на $NEW)"

echo "=== 3. Новый домен в nginx"
if [ -f "$CONF" ]; then
  ok "настройка nginx для $NEW уже есть, не трогаю"
else
  cat > "$CONF" <<NGX
server {
    listen 80;
    server_name $NEW www.$NEW;
    root $WEB;
    index index.html;
    location ~ /\.git { deny all; }
    location ^~ /deploy/ { deny all; }
    location ~* \.(jpg|jpeg|png|webp|svg)$ { expires 30d; add_header Cache-Control "public"; }
    location / { try_files \$uri \$uri/ =404; add_header Cache-Control "no-cache"; }
}
NGX
  ln -sf "$CONF" "/etc/nginx/sites-enabled/$NEW"
  if nginx -t >/dev/null 2>&1; then
    systemctl reload nginx
    ok "сайт добавлен в nginx: http://$NEW"
  else
    nginx -t
    rm -f "/etc/nginx/sites-enabled/$NEW" "$CONF"
    stop "nginx не принял настройку, я её удалил. Пришли этот вывод"
  fi
fi

echo "=== 4. HTTPS-сертификат для $NEW"
if grep -q "ssl_certificate" "$CONF" 2>/dev/null; then
  ok "сертификат уже есть"
else
  command -v certbot >/dev/null || { apt-get update -qq >/dev/null 2>&1; apt-get install -y -qq certbot python3-certbot-nginx >/dev/null 2>&1; }
  command -v certbot >/dev/null || stop "certbot не установлен и не поставился (http-версия уже работает: http://$NEW)"
  ARGS="--non-interactive --agree-tos --keep-until-expiring --redirect --cert-name $NEW --key-type ecdsa"
  certbot --nginx -d "$NEW" -d "www.$NEW" $ARGS >/tmp/psykate-certbot.log 2>&1 || \
  certbot --nginx -d "$NEW" -d "www.$NEW" $ARGS --register-unsafely-without-email >>/tmp/psykate-certbot.log 2>&1 || \
  { tail -15 /tmp/psykate-certbot.log; stop "сертификат не выдался, пришли этот вывод (http-версия уже работает: http://$NEW)"; }
  ok "сертификат выдан, продлевается автоматически"
fi

echo "=== 5. Старый адрес $OLD → $NEW (постоянное перенаправление)"
if [ ! -f "$OLDCONF" ]; then
  warn "настройки старого адреса нет, пропускаю"
elif grep -q "return 301 https://$NEW" "$OLDCONF"; then
  ok "перенаправление уже настроено"
else
  cp "$OLDCONF" "/root/$OLD.nginx.bak"
  CERT="/etc/letsencrypt/live/$OLD"
  {
    echo "server {"
    echo "    listen 80;"
    echo "    server_name $OLD;"
    echo "    location / { return 301 https://$NEW\$request_uri; }"
    echo "}"
    if [ -f "$CERT/fullchain.pem" ]; then
      echo "server {"
      echo "    listen 443 ssl;"
      echo "    server_name $OLD;"
      echo "    ssl_certificate $CERT/fullchain.pem;"
      echo "    ssl_certificate_key $CERT/privkey.pem;"
      [ -f /etc/letsencrypt/options-ssl-nginx.conf ] && echo "    include /etc/letsencrypt/options-ssl-nginx.conf;"
      [ -f /etc/letsencrypt/ssl-dhparams.pem ] && echo "    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;"
      echo "    location / { return 301 https://$NEW\$request_uri; }"
      echo "}"
    fi
  } > "$OLDCONF"
  if nginx -t >/dev/null 2>&1; then
    systemctl reload nginx
    ok "старый адрес теперь ведёт на https://$NEW (копия старой настройки: /root/$OLD.nginx.bak)"
  else
    nginx -t
    cp "/root/$OLD.nginx.bak" "$OLDCONF"
    systemctl reload nginx
    warn "nginx не принял перенаправление, вернул старую настройку. Новый домен при этом работает. Пришли этот вывод"
  fi
fi

echo "=== 6. Команда для обновлений"
cat > /usr/local/bin/kuznetsova-update <<EOF
#!/bin/sh
git -C $WEB pull --ff-only && chmod -R a+rX $WEB && echo "✅ сайт $NEW обновлён"
EOF
chmod +x /usr/local/bin/kuznetsova-update
ok "команда kuznetsova-update работает как раньше"

echo "=== 7. Проверка"
sleep 1
R1=$(curl -s -o /dev/null --max-time 10 -w '%{http_code}' "https://$NEW/")
R2=$(curl -s -o /dev/null --max-time 10 -w '%{http_code}' "https://www.$NEW/")
R3=$(curl -s -o /dev/null --max-time 10 -w '%{http_code} → %{redirect_url}' "https://$OLD/")
[ "$R1" = 200 ] && ok "https://$NEW/ → $R1" || warn "https://$NEW/ → $R1 (нужно 200). Пришли весь вывод"
[ "$R2" = 200 ] && ok "https://www.$NEW/ → $R2" || warn "https://www.$NEW/ → $R2 (нужно 200). Пришли весь вывод"
echo "   https://$OLD/ → $R3"
for s in mikalab.online grid.mikalab.online mikaagency.com.ua; do echo "   $s → $(curl -s -o /dev/null --max-time 8 -w '%{http_code}' https://$s)"; done
echo
ok "ГОТОВО! Новый адрес сайта: https://$NEW"
echo "Обновлять потом той же командой: kuznetsova-update"
