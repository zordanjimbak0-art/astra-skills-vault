---
name: vim-neovim-mastery
description: Vim/Neovim motions, macros, lazy.nvim, LSP, Telescope, productivity workflows
tags: [vim, neovim, lua, lsp, telescope, lazy.nvim, editor, productivity]
tier: on-demand
version: 1.0.0
---

# Vim/Neovim Mastery

## Essential Motions
```
NAVIGATION:  h j k l  w W b B e E  0 ^ $  gg G  Ctrl+d/u  { }  %
OPERATORS:   d(delete) c(change) y(yank) v(visual) > < =(indent)
TEXT OBJECTS: iw aw  i' a'  i{ a{  it at  ip ap
COMBOS: dw(del word) ci'(change in quotes) ya](yank around brackets)
```

## Power Commands
```vim
:%s/old/new/gc           " Replace all with confirmation
:5,15s/old/new/g         " Replace in line range
:g/pattern/d             " Delete matching lines
:g!/pattern/d            " Delete non-matching lines
ma / 'a / `a             " Set/jump mark a (line/exact)
qa ... q / @a / 100@a   " Record/play/repeat macro
"+y / "+p               " System clipboard yank/paste
```

## Neovim init.lua
```lua
vim.g.mapleader = ' '
vim.opt.number = true
vim.opt.relativenumber = true
vim.opt.tabstop = 2
vim.opt.shiftwidth = 2
vim.opt.expandtab = true
vim.opt.clipboard = 'unnamedplus'

local map = vim.keymap.set
map('n', '<leader>w', '<cmd>w<cr>', { desc = 'Save' })
map('n', '<leader>q', '<cmd>q<cr>', { desc = 'Quit' })
map('n', '<Esc>', '<cmd>nohlsearch<cr>')
```

## lazy.nvim Plugins
```lua
return {
  {
    'nvim-telescope/telescope.nvim',
    dependencies = { 'nvim-lua/plenary.nvim' },
    keys = {
      { '<leader>ff', '<cmd>Telescope find_files<cr>' },
      { '<leader>fg', '<cmd>Telescope live_grep<cr>' },
    },
  },
  {
    'neovim/nvim-lspconfig',
    config = function()
      local lsp = require('lspconfig')
      lsp.pyright.setup({})
      lsp.ts_ls.setup({})
      vim.keymap.set('n', 'gd', vim.lsp.buf.definition)
      vim.keymap.set('n', 'K', vim.lsp.buf.hover)
      vim.keymap.set('n', '<leader>rn', vim.lsp.buf.rename)
    end,
  },
  { 'nvim-treesitter/nvim-treesitter', build = ':TSUpdate' },
}
```

## Tips
- ci' changes inside quotes without selecting
- gf opens file under cursor
- :mksession + nvim -S for session restore
- :set spell + z= for spell suggestions