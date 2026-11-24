# Rollback plan for panel.wewnetrzna.test

The site is `panel.wewnetrzna.test` on `192.168.1.100`. The Nginx file is `/etc/nginx/sites-available/panel.wewnetrzna.test`.

## If the site breaks

1. On the server run `sudo nginx -t`. If the test fails, fix the file before reloading. Do not reload a broken config.
2. To turn HTTPS enforcement off for new visitors, delete the line `add_header Strict-Transport-Security ...` and reload Nginx.
3. To serve the site on HTTP again, delete the port 80 block that contains `return 301`. Reload Nginx. Port 80 will then fall through to the default site.

After each change:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

## What cannot be undone

HSTS cannot be cleared remotely. A browser that already received `Strict-Transport-Security: max-age=86400` will keep opening this name only over HTTPS for up to one day. Removing the header from Nginx does not erase that memory. Those browsers also will not offer a way to click through a certificate warning until the 86400 seconds pass.

The value was first set to `max-age=300` and checked with `curl -I`. Only after that check was it raised to `max-age=86400`.

## Mixed content

`/var/www/panel.wewnetrzna.test/index.html` contains only a heading. It loads no images, scripts, or styles, so there is no `http://` resource to fix.
