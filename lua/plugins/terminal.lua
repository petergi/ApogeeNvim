-- Only offer terminal tools that are available on this system.
---@type LazySpec
return {
  { "mgierada/lazydocker.nvim", cond = require("apogee.config").pack "docker" and vim.fn.executable "lazydocker" == 1 },
  {
    "AstroNvim/astrocore",
    opts = function(_, opts)
      -- Homebrew coreutils also calls GNU du "gdu". It is not the interactive disk viewer.
      if vim.fn.resolve(vim.fn.exepath "gdu"):find("/coreutils/", 1, true) then
        opts.mappings.n["<Leader>tu"] = false
      end
    end,
  },
}
