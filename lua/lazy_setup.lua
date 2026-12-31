-- Sets up lazy.nvim and AstroNvim. Load order, where later files override earlier:
--   1. AstroNvim's own defaults
--   2. lua/community.lua   ready-made modules from AstroCommunity
--   3. lua/plugins/*.lua   distribution settings

require("lazy").setup({
  {
    "AstroNvim/AstroNvim",
    version = "^7", -- stay on v7 releases
    import = "astronvim.plugins",
    opts = { -- these must be set here, before the plugins load
      mapleader = " ", -- Space
      maplocalleader = ",",
      icons_enabled = true, -- needs a Nerd Font
      pin_plugins = nil, -- nil pins core plugins to the versions AstroNvim tested
      update_notification = true, -- say when `:Lazy update` needs a second run
    },
  },
  { import = "community" },
  { import = "plugins" },
} --[[@as LazySpec]], {
  lockfile = require("apogee.lock").path(),
  -- The bundled plugins need no rock builds. Keep existing system and
  -- profile LuaRocks installations available without bootstrapping another.
  rocks = {
    enabled = vim.fn.executable "luarocks" == 1
      or vim.fn.executable(vim.fn.stdpath "data" .. "/lazy-rocks/hererocks/bin/luarocks") == 1,
  },
  local_spec = false, -- Use only trusted config from this profile.
  install = { colorscheme = { "astrotheme", "habamax" } },
  ui = { backdrop = 100 },
  performance = {
    rtp = {
      -- Built-in Vim plugins that are not needed.
      disabled_plugins = {
        "gzip",
        "netrwPlugin",
        "tarPlugin",
        "tohtml",
        "zipPlugin",
      },
    },
  },
} --[[@as LazyConfig]])
