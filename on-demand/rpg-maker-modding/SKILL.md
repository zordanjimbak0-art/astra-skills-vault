---
name: rpg-maker-modding
description: "Modifikasi game RPG Maker (MV/MZ), plugin JavaScript."
---

# RPG Maker Modding

## Deskripsi
Skill untuk memodifikasi game yang dibuat dengan RPG Maker MV dan MZ. Mencakup penulisan plugin JavaScript, pengeditan database JSON, ekstraksi dan penggantian asset grafis/audio, serta manipulasi event scripting.

## Kapan Menggunakan
- Modifikasi game RPG Maker MV/MZ (format data JSON + JavaScript)
- Penulisan plugin custom untuk menambah fitur baru
- Ekstraksi atau penggantian tileset, character sprite, dan BGM
- Editing database (actors, items, skills, enemies, maps)

## Prosedur

### 1. Struktur Folder Game RPG Maker MV/MZ
```
Game/
├── www/                    # atau langsung di root untuk MZ
│   ├── data/               # Database JSON
│   │   ├── Actors.json
│   │   ├── Items.json
│   │   ├── Map001.json
│   │   └── System.json
│   ├── img/                # Asset grafis (PNG)
│   │   ├── characters/
│   │   ├── tilesets/
│   │   └── pictures/
│   ├── audio/              # Sound & Music (OGG/M4A)
│   ├── js/                 # Engine JavaScript
│   │   └── plugins/        # Plugin folder
│   └── js/plugins.js       # Plugin configuration
├── Game.exe                # NW.js runtime
└── package.json
```

### 2. Editing Database JSON
```json
// Items.json - Contoh menambah item baru
{
  "id": 100,
  "name": "Super Potion",
  "description": "Restores 500 HP",
  "iconIndex": 32,
  "price": 1000,
  "effects": [{"code": 11, "dataId": 0, "value1": 0, "value2": 500}]
}
```

### 3. Menulis Plugin JavaScript
```javascript
/*:
 * @plugindesc Custom Plugin by DAFFA
 * @author DAFFA
 *
 * @param Max Gold
 * @desc Maximum gold player can hold
 * @default 9999999
 */

(function() {
    var parameters = PluginManager.parameters('DaffaPlugin');
    var maxGold = Number(parameters['Max Gold'] || 9999999);
    
    var _Game_Party_maxGold = Game_Party.prototype.maxGold;
    Game_Party.prototype.maxGold = function() {
        return maxGold;
    };
})();
```

### 4. Dekripsi Asset (jika dienkripsi)
Game RPG Maker MV/MZ bisa mengenkripsi asset dengan key di System.json:
- Cari `encryptionKey` di `data/System.json`
- Gunakan tool RPG Maker Decrypter untuk bulk decrypt
- File terenkripsi memiliki header tambahan 16 byte

## Best Practices
- Backup folder `data/` dan `js/plugins/` sebelum modifikasi
- Test plugin satu per satu untuk menghindari konflik
- Gunakan F8 di game untuk membuka DevTools (debugging)
- Perhatikan kompatibilitas MV vs MZ (API sedikit berbeda)

## Referensi Tools
- **RPG Maker MV/MZ**: Editor resmi
- **VS Code**: Untuk editing plugin JavaScript
- **RPG Maker Decrypter**: Dekripsi asset terenkripsi
- **Tiled Map Editor**: Alternatif editor tilemap
- **GIMP/Photoshop**: Editing sprite dan tileset
