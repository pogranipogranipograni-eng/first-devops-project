# How to issue a new certificate

The CA files are on this computer, in `homeworke/lesson-15/pki`. Nginx runs on `ubuntu@192.168.1.100`. A new site certificate is signed with `posredni.key`. `korzen.key` stays on this computer. Do not copy it to the server.

In the commands below, `NAME` is the site DNS name, for example `wiki.wewnetrzna.test`.

## 1. Make a request

```bash
cd ~/devopsKurs/first-devops-project/homeworke/lesson-15/pki

openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out NAME.key
chmod 600 NAME.key

openssl req -new -utf8 -key NAME.key -out NAME.csr \
  -subj "/C=PL/O=Firma Wewnetrzna/CN=NAME"
```

`NAME.key` is the site private key. `NAME.csr` is the request. There is no certificate yet.

## 2. Add the extra fields

```bash
cat > NAME-ext.cnf <<'EOF'
basicConstraints = critical, CA:FALSE
keyUsage = critical, digitalSignature
extendedKeyUsage = serverAuth
subjectAltName = DNS:NAME
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid,issuer
EOF
```

`CA:FALSE` means this is a site certificate, not another CA. The browser checks the name in `subjectAltName`.

## 3. Sign it with the intermediate CA

```bash
openssl x509 -req -in NAME.csr \
  -CA posredni.crt -CAkey posredni.key -CAcreateserial \
  -out NAME.crt -days 200 -sha256 -extfile NAME-ext.cnf
```

This writes `NAME.crt`. It is valid for 200 days. `posredni.srl` stores the serial number. Do not delete that file.

Check:

```bash
openssl verify -CAfile korzen.crt -untrusted posredni.crt NAME.crt
openssl x509 -in NAME.crt -noout -subject -issuer -ext subjectAltName -nameopt utf8
```

You should see `NAME.crt: OK`. The issuer is `Firma Wewnetrzna Intermediate CA`. The SAN contains `DNS:NAME`.

## 4. Build the chain file

The order matters: site certificate, then intermediate, then root.

```bash
cat NAME.crt posredni.crt korzen.crt > NAME-fullchain.pem
grep -c "BEGIN CERTIFICATE" NAME-fullchain.pem
```

You should see `3`. The private key does not go into this file.

## 5. Put it on Nginx

Copy only two files to `ubuntu@192.168.1.100`: `NAME-fullchain.pem` and `NAME.key`.

```bash
sudo install -d -m 755 /etc/ssl/lekcja-15 /var/www/NAME
sudo install -m 644 NAME-fullchain.pem /etc/ssl/lekcja-15/NAME-fullchain.pem
sudo install -m 640 -g www-data NAME.key /etc/ssl/lekcja-15/NAME.key
echo '<h1>NAME</h1>' | sudo tee /var/www/NAME/index.html
```

Create `/etc/nginx/sites-available/NAME`:

```nginx
server {
    listen 443 ssl;
    listen [::]:443 ssl;
    server_name NAME;

    root /var/www/NAME;
    index index.html;

    ssl_certificate     /etc/ssl/lekcja-15/NAME-fullchain.pem;
    ssl_certificate_key /etc/ssl/lekcja-15/NAME.key;
}
```

```bash
sudo ln -sfn /etc/nginx/sites-available/NAME /etc/nginx/sites-enabled/NAME
sudo nginx -t
sudo systemctl reload nginx
```

`nginx -t` should say `syntax is ok` and `test is successful`.

On the computer where you open the site, add this line to `/etc/hosts`:

```text
192.168.1.100 NAME
```

## 6. Check the three certificates

On the server:

```bash
echo | openssl s_client -connect 127.0.0.1:443 -servername NAME -showcerts
```

There should be three `BEGIN CERTIFICATE` blocks:

1. `CN=NAME`, issued by `Firma Wewnetrzna Intermediate CA`
2. `Firma Wewnetrzna Intermediate CA`, issued by `Firma Wewnetrzna Root CA`
3. `Firma Wewnetrzna Root CA`, issued by itself
