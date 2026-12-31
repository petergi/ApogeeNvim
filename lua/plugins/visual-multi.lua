-- ApogeeNvim additions on top of astrocommunity.editing-support.vim-visual-multi.
--
-- Ctrl+Up and Ctrl+Down add cursors. AstroNvim also uses them to resize splits,
-- but spells them `<C-Up>` where the module has `<C-up>`. Neovim treats those as
-- the same key, so which one won was random at each start. Keep only one.
--
-- On macOS, Mission Control normally takes both keys before Neovim sees them.
-- That is intended here: use Ctrl+N for multiple cursors instead.

---@type LazySpec
return {
  "AstroNvim/astrocore",
  ---@param opts AstroCoreOpts
  opts = function(_, opts)
    local n = opts.mappings.n
    for lower, upper in pairs { ["<C-up>"] = "<C-Up>", ["<C-down>"] = "<C-Down>" } do
      if n[lower] then
        n[upper], n[lower] = n[lower], nil
      end
    end
  end,
}
