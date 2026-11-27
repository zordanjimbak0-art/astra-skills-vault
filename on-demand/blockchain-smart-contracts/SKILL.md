---
name: blockchain-smart-contracts
description: "Pengembangan smart contract Solidity untuk Ethereum."
---

# Blockchain Smart Contracts Engineering (Solidity & Hardhat)

Modul keahlian khusus untuk merancang, menguji, mengaudit, dan menyebarkan (deploy) Smart Contract berbasis EVM (Ethereum Virtual Machine) menggunakan bahasa Solidity dan lingkungan pengembangan modern (Hardhat / Foundry).

## Deskripsi
Keahlian ini mencakup penulisan kontrak pintar Solidity (v0.8.x+) yang aman dan hemat gas (gas-optimized), implementasi standar token (ERC-20, ERC-721, ERC-1155), mekanisme Upgradeability (Proxy patterns: UUPS, Transparent Upgradeable Proxy), pengujian unit komprehensif (Unit Testing & Fuzz Testing), simulasi fork jaringan nyata, audit keamanan terhadap serangan umum (Reentrancy, Front-running, Flash Loans, Integer Overflow), serta deployment dan verifikasi source code otomatis di Etherscan / block explorer.

## Kapan Menggunakan
- Membangun aplikasi terdesentralisasi (DApps), protokol DeFi, marketplace NFT, atau mekanisme DAO on-chain.
- Menulis logika bisnis tidak dapat diubah (immutable) yang dieksekusi di jaringan Ethereum, Arbitrum, Optimism, Polygon, atau EVM compatible chains lainnya.
- Melakukan optimasi konsumsi gas (Gas Optimization) pada smart contract dengan analisis storage slot packing dan inline Yul/assembly.
- Menulis automated test suite komprehensif dengan cakupan kode 100% menggunakan Hardhat Chai matchers atau Foundry Forge.
- Menjalankan migrasi kontrak pintar dan script verifikasi kontrak otomatis di testnet (Sepolia, Holesky) dan mainnet.

## Prosedur
1. **Setup Lingkungan Proyek (Hardhat / Foundry):**
   - Inisialisasi proyek: `npx hardhat init` atau `forge init`.
   - Pasang library kontrak standar yang telah diaudit: `@openzeppelin/contracts` dan `@openzeppelin/contracts-upgradeable`.
2. **Pengembangan Smart Contract Solidity:**
   - Gunakan versi Solidity stabil terbaru (`pragma solidity ^0.8.20;`).
   - Terapkan design patterns yang teruji: Checks-Effects-Interactions pattern, Pull over Push payments, dan ReentrancyGuard.
   - Optimalkan struktur data storage: kelompokkan tipe data yang ukurannya total 32 bytes ke dalam slot storage yang sama (variable packing).
3. **Penyusunan Automated Test Suite:**
   - Buat unit tests berbasis TypeScript menggunakan Ethers.js / Viem dan Hardhat Network.
   - Uji skenario positif, kondisi revert yang diharapkan (`expect(...).to.be.revertedWithCustomError`), dan pengujian berbasis waktu (`time.increase`).
   - Lakukan fuzz testing dan invariant testing untuk memvalidasi batasan ekstrim variabel.
4. **Audit Keamanan Statis:**
   - Jalankan tool analisa statis Slither (`slither .`) untuk mendeteksi kerentanan otomatis.
   - Periksa konsumsi gas per fungsi menggunakan plugin `hardhat-gas-reporter`.
5. **Deployment & Verifikasi Kode:**
   - Siapkan script deployment menggunakan Hardhat Ignition atau script Ethers.js dengan private key yang tersimpan aman di environment variables.
   - Deploy ke jaringan target: `npx hardhat ignition deploy ./ignition/modules/Token.ts --network sepolia`.
   - Verifikasi kontrak di Etherscan: `npx hardhat verify --network sepolia <CONTRACT_ADDRESS> <CONSTRUCTOR_ARGS>`.

## Best Practices
- **Checks-Effects-Interactions Pattern:** Selalu periksa kondisi terlebih dahulu (`require`), ubah state internal kontrak, dan baru lakukan transfer eksternal ETH/token di akhir untuk meniadakan celah Reentrancy.
- **Custom Errors over Revert Strings:** Gunakan sintaks `error MyCustomError(); revert MyCustomError();` alih-alih `require(condition, "Very Long Error String")` untuk menghemat gas saat deploy dan eksekusi.
- **OpenZeppelin Contracts:** Jangan membuat ulang logika standar kriptografi atau token dari nol; selalu warisi (inherit) kontrak OpenZeppelin yang teruji.
- **Storage vs Memory vs Calldata:** Gunakan `calldata` untuk parameter fungsi `external` bertipe array atau string yang hanya dibaca guna memangkas biaya gas secara signifikan.
- **Audited Libraries & Formal Verification:** Untuk kontrak bernilai tinggi (TVL besar), lakukan audit manual independen dan formal verification sebelum peluncuran mainnet.

## Referensi Tools
- **Hardhat & Foundry:** Framework kompilasi, testing, simulasi fork, dan deployment kontrak pintar.
- **Solidity Compiler (`solc`):** Compiler bahasa Solidity ke bytecode EVM.
- **OpenZeppelin Contracts:** Library standar implementasi ERC dan kontrol akses berbasis peran (AccessControl).
- **Slither & Mythril:** Alat analisa keamanan statis dan deteksi kerentanan smart contract.
- **Ethers.js / Viem:** Library interaksi JavaScript/TypeScript ke node blockchain Ethereum RPC.
