-- ApogeeNvim options on top of `astrocommunity.test.neotest` (imported in `community.lua`),
-- which provides the plugin, its `<Leader>T` mappings and the diagnostic formatting.

---@type LazySpec
return {
  "nvim-neotest/neotest",
  opts = {
    status = { virtual_text = true },
    output = { open_on_run = true },
  },
}
