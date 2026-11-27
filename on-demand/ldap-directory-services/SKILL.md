---
name: ldap-directory-services
description: "Konfigurasi LDAP directory (OpenLDAP/AD LDS), query filter LDIF."
---

# LDAP Directory Services & Identity Management

Skill ini memberikan instruksi teknis lengkap untuk merancang, mengonfigurasi, dan mengoperasikan layanan direktori terpusat berbasis Lightweight Directory Access Protocol (LDAP), seperti OpenLDAP dan Active Directory Lightweight Directory Services (AD LDS). Membahas struktur hirarki DIT, penulisan LDIF, filter pencarian kompleks, dan integrasi SSSD/PAM.

## Deskripsi
LDAP adalah protokol standar internet untuk membaca dan memodifikasi direktori hierarkis berbasis atribut (Directory Information Tree / DIT). Layanan LDAP dioptimalkan secara ekstrem untuk operasi baca (*read-heavy*), menjadikannya fondasi utama dalam Single Sign-On (SSO), manajemen identitas terpusat (IAM), autentikasi server Linux via PAM/SSSD, serta integrasi RBAC pada aplikasi perusahaan seperti GitLab, Jenkins, VPN Gateway, dan Nextcloud.

## Kapan Menggunakan
- Menyatukan basis data kredensial login (user, password, grup) untuk seluruh infrastruktur server.
- Mengintegrasikan autentikasi aplikasi internal dengan Active Directory Domain Services atau OpenLDAP.
- Mengotomasi sinkronisasi data akun pengguna menggunakan file LDIF (LDAP Data Interchange Format).
- Melakukan audit keanggotaan grup (`memberOf`) dan hak akses pengguna secara hierarkis.
- Membangun replikasi direktori multi-master (syncrepl) untuk ketersediaan tinggi (*high availability*).

## Prosedur

### 1. Struktur Data LDIF dan Penambahan Entitas
Buat file data awal `users.ldif` untuk struktur Organizational Unit (OU), Group, dan User:
```ldif
# Membuat Organizational Unit
dn: ou=People,dc=corp,dc=internal
objectClass: top
objectClass: organizationalUnit
ou: People

dn: ou=Groups,dc=corp,dc=internal
objectClass: top
objectClass: organizationalUnit
ou: Groups

# Membuat Grup Pengguna
dn: cn=developers,ou=Groups,dc=corp,dc=internal
objectClass: top
objectClass: posixGroup
cn: developers
gidNumber: 5000

# Membuat Akun User
dn: uid=daffa,ou=People,dc=corp,dc=internal
objectClass: top
objectClass: person
objectClass: organizationalPerson
objectClass: inetOrgPerson
objectClass: posixAccount
objectClass: shadowAccount
uid: daffa
cn: Daffa Pratama
sn: Pratama
mail: daffa@corp.internal
uidNumber: 1001
gidNumber: 5000
homeDirectory: /home/daffa
loginShell: /bin/bash
userPassword: {SSHA}SampleEncryptedPasswordHashGoesHere==
```

Eksekusi penambahan entitas menggunakan `ldapadd`:
```bash
ldapadd -x -D "cn=admin,dc=corp,dc=internal" -W -f users.ldif
```

### 2. Eksekusi Query dan Filter Pencarian Kompleks
Gunakan `ldapsearch` dengan operator logika (`&` AND, `|` OR, `!` NOT):
```bash
# Mencari semua user di OU People yang aktif dan memiliki email
ldapsearch -x -H ldaps://ldap.corp.internal -b "ou=People,dc=corp,dc=internal" \
  "(&(objectClass=inetOrgPerson)(mail=*))" cn mail uidNumber

# Mencari user yang menjadi anggota grup developers ATAU sysadmin
ldapsearch -x -b "dc=corp,dc=internal" \
  "(|(memberOf=cn=developers,ou=Groups,dc=corp,dc=internal)(memberOf=cn=sysadmin,ou=Groups,dc=corp,dc=internal))"

# Modifikasi atribut user menggunakan LDIF modifikasi
ldapmodify -x -D "cn=admin,dc=corp,dc=internal" -W <<EOF
dn: uid=daffa,ou=People,dc=corp,dc=internal
changetype: modify
replace: mail
mail: daffa.new@corp.internal
EOF
```

### 3. Integrasi Host Linux Menggunakan SSSD (`/etc/sssd/sssd.conf`)
Konfigurasi klien Linux agar dapat login langsung menggunakan kredensial LDAP:
```ini
[sssd]
services = nss, pam
domains = LDAP

[domain/LDAP]
id_provider = ldap
auth_provider = ldap
ldap_uri = ldaps://ldap.corp.internal:636
ldap_search_base = dc=corp,dc=internal
ldap_tls_reqcert = demand
ldap_tls_cacert = /etc/ssl/certs/corp-ca.crt
ldap_default_bind_dn = cn=readonly-svc,ou=Services,dc=corp,dc=internal
ldap_default_authtok = SecretTokenPassword123
cache_credentials = true
enumerate = false
```
Aktifkan dan restart layanan:
```bash
chmod 600 /etc/sssd/sssd.conf
systemctl restart sssd
pam-auth-update --enable mkhomedir
```

## Best Practices
1. **Wajib Enkripsi (StartTLS / LDAPS):** Jangan pernah izinkan transmisi password dalam format cleartext pada port 389. Selalu gunakan LDAPS (port 636) atau negosiasi StartTLS dengan sertifikat CA valid.
2. **Indeks Atribut Pencarian:** Pada konfigurasi server (`cn=config`), tambahkan indeks `eq,sub` pada atribut yang sering dicari seperti `uid`, `mail`, `memberOf`, dan `sAMAccountName` untuk mencegah degradasi performa I/O.
3. **Nonaktifkan Anonymous Bind:** Selalu tetapkan `olcDisallows: bind_anon` agar pengguna asing di jaringan tidak dapat mencuri daftar direktori karyawan/server.
4. **Gunakan Service Account Read-Only Terpisah:** Berikan akun bind khusus dengan izin seminimal mungkin untuk integrasi aplikasi pihak ketiga (Nextcloud, Grafana, dll.).
5. **Caching Kredensial di Client:** Aktifkan `cache_credentials = true` pada SSSD klien agar user tetap dapat login saat server LDAP sedang maintenance sementara.

## Referensi Tools
- **OpenLDAP Binaries:** `slapd`, `slapindex`, `slapcat`, `slapadd`
- **LDAP Client CLI:** `ldapsearch`, `ldapadd`, `ldapmodify`, `ldapdelete`, `ldappasswd`
- **Client Daemons:** SSSD (`sssd`), NSCD, PAM (`pam_ldap.so`)
- **GUI Administration:** Apache Directory Studio, phpLDAPadmin.
