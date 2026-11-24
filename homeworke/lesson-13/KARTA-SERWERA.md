# Server card

Run the commands as user `ubuntu` on this machine.

Name:

```bash
hostname
```

Result: `web-01`.

Address:

```bash
hostname -I
```

Result: `192.168.1.100`.

## Versions

Command:

```bash
sudo nginx -v
```

Result: `nginx version: nginx/1.22.1`. Plain `nginx -v` on this account prints `command not found`, because `/usr/sbin` is not in `PATH`.

Command:

```bash
apache2 -v
```

Result: `command not found`. Apache is not installed. The directory `/var/log/apache2` does not exist.

## Open ports and processes

Command:

```bash
sudo ss -tulpn
```

| Protocol | Address | Port | Process |
|---|---|---|---|
| tcp | 0.0.0.0 and [::] | 22 | sshd |
| tcp | 0.0.0.0 and [::] | 80 | nginx |
| tcp | 0.0.0.0 and [::] | 443 | nginx |
| tcp | 0.0.0.0 and [::] | 5355 | systemd-resolve |
| tcp | 127.0.0.53 and 127.0.0.54 | 53 | systemd-resolve |
| udp | 0.0.0.0 and [::] | 5355 | systemd-resolve |
| udp | 127.0.0.53 and 127.0.0.54 | 53 | systemd-resolve |
| udp | 192.168.1.100 | 68 | systemd-network |

## Active virtual hosts

Directories, names, and logs. The enabled sites are the files this command prints:

```bash
sudo nginx -T
```

No host sets its own `access_log` or `error_log`, so all of them use the logs from the main config:

```bash
sudo grep -E "access_log|error_log" /etc/nginx/nginx.conf
```

Access log: `/var/log/nginx/access.log`. Error log: `/var/log/nginx/error.log`.

### default

File: `/etc/nginx/sites-enabled/default`.

- Listens on port 80, IPv4 and IPv6, as `default_server`.
- Name: `server_name _`. It catches HTTP requests that match no other host.
- Directory: `/var/www/html`.
- Logs: `/var/log/nginx/access.log`, `/var/log/nginx/error.log`.

### api.wewnetrzna.test

File: `/etc/nginx/sites-enabled/api.wewnetrzna.test`.

- Listens on port 443, IPv4 and IPv6.
- Name: `api.wewnetrzna.test`.
- Directory: `/var/www/api.wewnetrzna.test`.
- Certificate: `/etc/ssl/lekcja-15/serwer-fullchain.pem`. Key: `/etc/ssl/lekcja-15/serwer.key`.
- Logs: `/var/log/nginx/access.log`, `/var/log/nginx/error.log`.

### panel.wewnetrzna.test

File: `/etc/nginx/sites-enabled/panel.wewnetrzna.test`.

- Port 80: redirect `301` to `https://$host$request_uri`. This block has no site directory.
- Port 443: name `panel.wewnetrzna.test`, directory `/var/www/panel.wewnetrzna.test`.
- Certificate: `/etc/ssl/lekcja-15/panel-fullchain.pem`. Key: `/etc/ssl/lekcja-15/panel.key`.
- Logs: `/var/log/nginx/access.log`, `/var/log/nginx/error.log`.
