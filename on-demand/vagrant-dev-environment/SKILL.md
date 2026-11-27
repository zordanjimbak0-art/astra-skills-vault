---
name: vagrant-dev-environment
description: "Provisi lingkungan development otomatis Vagrant."
---

# Vagrant Development Environment Automation

Skill ini memuat instruksi lengkap untuk membangun, mereplikasi, dan mengotomasi lingkungan pengembangan (development environment) menggunakan HashiCorp Vagrant. Meliputi penulisan Vagrantfile tingkat lanjut, multi-machine networking, sinkronisasi direktori, serta integrasi provisioner (Shell, Ansible, Puppet).

## Deskripsi
HashiCorp Vagrant adalah tool orkestrasi virtualisasi deklaratif yang membungkus hypervisor seperti VirtualBox, Hyper-V, Libvirt/KVM, dan Docker. Melalui file konfigurasi `Vagrantfile`, seluruh tim developer dapat memutar infrastruktur identik (Infrastructure as Code) dalam hitungan menit, menghilangkan problem *"it works on my machine"*.

## Kapan Menggunakan
- Menyiapkan stack development lokal yang identik di semua komputer anggota tim.
- Menguji skenario arsitektur terdistribusi multi-node (misal: cluster database, web load balancer + backend).
- Menjalankan testing automasi skrip provisioning (Ansible playbook / Bash bootstrap) sebelum deploy ke cloud.
- Mengisolasi dependensi proyek legacy (PHP versi lama, Node.js versi khusus, kernel lawas) dari OS utama.
- Menyediakan lab pengujian jaringan lokal terisolasi dengan IP statis privat.

## Prosedur

### 1. Inisialisasi dan Konfigurasi Vagrantfile Dasar
```ruby
# -*- mode: ruby -*-
# vi: set ft=ruby :

Vagrant.configure("2") do |config|
  # Base Box resmi Ubuntu 22.04 LTS
  config.vm.box = "ubuntu/jammy64"

  # Port Forwarding: Akses Nginx guest pada port 8080 host
  config.vm.network "forwarded_port", guest: 80, host: 8080, auto_correct: true

  # Private Network dengan IP Statis
  config.vm.network "private_network", ip: "192.168.56.10"

  # Sinkronisasi folder project ke dalam guest VM
  config.vm.synced_folder "./src", "/var/www/html", type: "virtualbox"

  # Tuning Provider (VirtualBox)
  config.vm.provider "virtualbox" do |vb|
    vb.name = "dev-web-server"
    vb.memory = "2048"
    vb.cpus = 2
    vb.customize ["modifyvm", :id, "--natdnshostresolver1", "on"]
  end

  # Shell Provisioner Inline
  config.vm.provision "shell", inline: <<-SHELL
    apt-get update -y
    apt-get install -y nginx git curl
    systemctl enable --now nginx
  SHELL
end
```

### 2. Konfigurasi Multi-Machine Architecture (Web + Database)
Untuk mensimulasikan lingkungan terdistribusi dalam satu file `Vagrantfile`:
```ruby
Vagrant.configure("2") do |config|
  config.vm.box = "ubuntu/jammy64"

  # Node 1: Database Server
  config.vm.define "db" do |db|
    db.vm.hostname = "db.local"
    db.vm.network "private_network", ip: "192.168.56.11"
    db.vm.provider "virtualbox" do |v|
      v.memory = 2048
    end
    db.vm.provision "shell", path: "scripts/setup-db.sh"
  end

  # Node 2: Web/API Server
  config.vm.define "web" do |web|
    web.vm.hostname = "web.local"
    web.vm.network "private_network", ip: "192.168.56.12"
    web.vm.network "forwarded_port", guest: 3000, host: 3000
    web.vm.provider "virtualbox" do |v|
      v.memory = 1024
    end
    web.vm.provision "ansible" do |ansible|
      ansible.playbook = "playbooks/web.yml"
    end
  end
end
```

### 3. Operasional Siklus Hidup Vagrant CLI
```bash
# Menjalankan seluruh mesin virtual terdefinisi
vagrant up

# Menjalankan hanya satu mesin spesifik pada konfigurasi multi-machine
vagrant up web

# Mengakses shell SSH ke dalam mesin
vagrant ssh web

# Memaksa re-run skrip provisioning tanpa reboot VM
vagrant provision

# Menunda mesin (suspend) untuk menghemat RAM host
vagrant suspend

# Menghapus seluruh resource VM dan membersihkan disk
vagrant destroy -f
```

### 4. Menggunakan Provider Alternatif (Hyper-V di Windows)
Jika VirtualBox tidak tersedia atau konflik dengan WSL2:
```bash
# Menjalankan Vagrant dengan provider native Windows Hyper-V
vagrant up --provider=hyperv
```

## Best Practices
1. **Gunakan Base Box Resmi & Terverifikasi:** Pilih base box yang disediakan oleh maintainer resmi (seperti `ubuntu/*`, `debian/*`, `generic/*`) dari Vagrant Cloud untuk menjamin keamanan.
2. **Kunci Versi Box:** Tentukan parameter `config.vm.box_version` pada `Vagrantfile` untuk mencegah perbedaan versi OS di antara anggota tim.
3. **Optimasi Synced Folders:** Jika menggunakan Windows host, gunakan NFS atau rsync (`type: "rsync"`) untuk folder dengan ribuan file kecil (misal: `node_modules` atau `vendor`) agar I/O tidak lambat.
4. **Pisahkan Skrip Provisioner:** Hindari inline shell script yang terlalu panjang; letakkan pada folder `scripts/` atau gunakan Ansible playbook modular.
5. **Gunakan `.vagrant/` pada `.gitignore`:** Selalu sertakan direktori `.vagrant/` dalam file `.gitignore` agar ID mesin lokal tidak ikut ter-commit ke repository Git.

## Referensi Tools
- **Vagrant CLI:** `vagrant up`, `vagrant halt`, `vagrant reload`, `vagrant package`, `vagrant box`
- **Supported Providers:** VirtualBox, Hyper-V, VMware Workstation, Libvirt (Linux KVM), Docker
- **Integrasi Provisioner:** Shell, Ansible Local/Remote, Docker Compose, Salt, Chef, Puppet.
