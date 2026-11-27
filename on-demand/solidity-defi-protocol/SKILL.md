---
name: solidity-defi-protocol
description: "Pengembangan protokol DeFi Solidity, yield farming, AMM, flash loans."
---

# Solidity DeFi Protocol Engineering & Security Auditing

Panduan arsitektur dan operasional komprehensif untuk perancangan protokol Decentralized Finance (DeFi) pada Ethereum Virtual Machine (EVM) menggunakan bahasa Solidity modern. Skill ini mencakup implementasi Automated Market Maker (AMM berformula Constant Product $x \cdot y = k$), mekanisme Yield Farming & Staking Rewards, integrasi Flash Loans tanpa kolateral, serta metodologi audit keamanan smart contract untuk mencegah exploit reentrancy, oracle manipulation, dan precision loss.

## Deskripsi
Protokol DeFi mengelola miliaran dolar modal likuiditas terdesentralisasi secara otonom melalui kode smart contract di jaringan blockchain. Karena sifat transaksi EVM yang bersifat *immutable* dan *permissionless*, setiap kesalahan kecil dalam logika matematika atau urutan eksekusi dapat berakibat pada pengurasan dana total (*catastrophic hack*).

Skill ini dirancang untuk agen ASTRA AI guna memandu Komandan DAFFA dalam:
- Merancang dan menerapkan model likuiditas AMM (pola Uniswap v2 / v3) dan token swap pool.
- Membangun kontrak staking dan distribusi insentif imbal hasil (*yield farming*) berbasis algoritma MasterChef atau Synthetix.
- Mengintegrasikan fungsi pinjaman kilat (*flash loans*) via Aave v3 atau Balancer dengan proteksi ketat.
- Melakukan audit keamanan pra-rilis menggunakan analisis statis (Slither), fuzzing (Foundry/Echidna), dan verifikasi formal.
- Mencegah vektor serangan umum seperti Reentrancy, Front-Running/MEV, Flash Loan Price Manipulation, dan Read-only Reentrancy.

## Kapan Menggunakan
- Saat membangun protokol AMM DEX (Decentralized Exchange), lending market, stablecoin algoritmik, atau brankas yield (*yield aggregator vault*).
- Ketika menambahkan integrasi pinjaman kilat (Flash Loan) untuk arbitrase atau likuidasi utang otomatis.
- Saat menyusun kontrak insentif staking token ERC-20 / ERC-4626 Tokenized Vault standard.
- Ketika melakukan tinjauan kode audit keamanan mendalam terhadap smart contract sebelum peluncuran mainnet.
- Saat melakukan simulasi unit test dan invariant testing menggunakan framework Foundry (`forge test`).

## Prosedur

### 1. Inisialisasi Lingkungan Pengembangan Foundry
Foundry adalah toolchain pengujian dan pembangunan kontrak pintar standar industri EVM:
```bash
# Inisialisasi repositori kontrak pintar baru
forge init defi_core --no-commit

# Menginstal pustaka keamanan OpenZeppelin & Solmate
forge install OpenZeppelin/openzeppelin-contracts --no-commit
forge install transmissions11/solmate --no-commit

# Menjalankan build dan pengujian invariant berbasis fuzzing
forge test -vvvv
```

### 2. Implementasi Pola AMM Constant Product Sederhana ($x \cdot y = k$)
Mekanisme swap token terdesentralisasi dengan proteksi ReentrancyGuard:
```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

contract MiniAMM is ReentrancyGuard {
    IERC20 public immutable token0;
    IERC20 public immutable token1;

    uint256 public cadangan0;
    uint256 public cadangan1;

    constructor(address _token0, address _token1) {
        token0 = IERC20(_token0);
        token1 = IERC20(_token1);
    }

    // Melakukan swap token0 untuk token1 dengan fee 0.3%
    function swap(uint256 amountIn, uint256 minOut) external nonReentrant returns (uint256 amountOut) {
        require(amountIn > 0, "Jumlah input harus > 0");

        token0.transferFrom(msg.sender, address(this), amountIn);

        // Perhitungan fee 0.3% (997/1000)
        uint256 amountInWithFee = amountIn * 997;
        uint256 numerator = amountInWithFee * cadangan1;
        uint256 denominator = (cadangan0 * 1000) + amountInWithFee;
        amountOut = numerator / denominator;

        require(amountOut >= minOut, "Slippage melebihi batas!");

        token1.transfer(msg.sender, amountOut);

        cadangan0 = token0.balanceOf(address(this));
        cadangan1 = token1.balanceOf(address(this));
    }
}
```

### 3. Eksekusi Arbitrase Melalui Callback Flash Loan
Pola peminjaman dana kilat dengan kewajiban pembayaran kembali dalam satu blok transaksi:
```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

interface IFlashLender {
    function flashLoan(address penerima, address token, uint256 jumlah, bytes calldata data) external;
}

contract ArbitrageBot {
    address public immutable owner;

    constructor() {
        owner = msg.sender;
    }

    function onFlashLoan(
        address penginisiasi,
        address token,
        uint256 jumlah,
        uint256 fee,
        bytes calldata data
    ) external returns (bytes32) {
        require(penginisiasi == address(this), "Pengirim pinjaman tidak sah!");

        // 1. Eksekusi logika swap di DEX eksternal dengan profit
        // 2. Setujui pengembalian pinjaman pokok + fee
        uint256 totalPelunasan = jumlah + fee;
        IERC20(token).approve(msg.sender, totalPelunasan);

        return keccak256("ERC3156FlashBorrower.onFlashLoan");
    }
}
```

### 4. Pipeline Audit Keamanan Otomatis (Static Analysis & Slither)
Jalankan penganalisis statis sebelum melakukan audit manual:
```bash
# Menjalankan pemindaian kerentanan Slither
slither . --checklist --exclude-dependencies

# Menjalankan Echidna untuk property-based testing / fuzzing
echidna . --contract InvariantAuditTest --config echidna.yaml
```

## Best Practices
1. **Pola Checks-Effects-Interactions (CEI):** Selalu ubah state variabel kontrak sebelum melakukan transfer token atau panggilan eksternal (`.call()`) guna meniadakan risiko reentrancy.
2. **Gunakan Oracle TWAP / Chainlink Terverifikasi:** Jangan pernah mengandalkan spot balance AMM (`token.balanceOf`) sebagai referensi harga aset, karena sangat rentan dimanipulasi dengan flash loans.
3. **Mencegah Precision Loss:** Lakukan operasi perkalian terlebih dahulu sebelum pembagian: `(x * y) / z`, bukan `(x / z) * y`.
4. **Gunakan Standard ERC-4626 untuk Brankas (Vaults):** Waspadai serangan inflasi share pada deposit pertama (*first-deposit frontrunning attack*) dengan mencetak dead shares ke address(0).
5. **Gunakan SafeERC20:** Gunakan wrapper `SafeERC20` OpenZeppelin untuk menangani token non-standar yang tidak mengembalikan nilai boolean saat `transfer` atau `transferFrom` (misalnya USDT).

## Referensi Tools
- **Framework & Testing:** Foundry (`forge`, `cast`, `anvil`), Hardhat
- **Static Security Analyzers:** Slither, Mythril, Aderyn
- **Fuzzing & Formal Verification:** Echidna, Certora Prover, Halmos
- **Standard Libraries:** OpenZeppelin Contracts, Solmate, PRBMath (Fixed-point math)
- **Monitoring & SecOps:** Forta Network, OpenZeppelin Defender
