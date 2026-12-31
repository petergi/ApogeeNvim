if not require("apogee.config").pack "json" then return {} end

-- ApogeeNvim additions on top of `astrocommunity.pack.json` (imported in `community.lua`).

---@type LazySpec
return {
  "AstroNvim/astrocore",
  ---@type AstroCoreOpts
  opts = {
    autocmds = {
      auto_conceallevel_for_json = {
        {
          event = "FileType",
          desc = "Show quotes and disable spell checking in JSON files",
          pattern = { "json", "jsonc", "json5" },
          callback = function()
            vim.wo.spell = false
            vim.wo.conceallevel = 0
          end,
        },
      },
    },
    treesitter = { ensure_installed = { "json5" } },
  },
}
