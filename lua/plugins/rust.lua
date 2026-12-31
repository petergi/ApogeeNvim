if not require("apogee.config").pack "rust" then return {} end

-- The Rust pack points CodeLLDB at $MASON/share/lldb, but Mason uses opt/lldb.
-- Let rustaceanvim find the debugger and its bundled library together.
---@type LazySpec
return {
  "mrcjkb/rustaceanvim",
  -- AstroNvim currently selects nvim-nio v1.10.1. Drop this override once a
  -- tagged release includes #34 (Neovim 0.13 client methods during test discovery).
  specs = {
    { "nvim-neotest/nvim-nio", optional = true, commit = "edcc181a875301dd21840189aa2f2f9ad69fc172" },
  },
  opts = function(_, opts)
    if opts.dap then opts.dap.adapter = nil end
  end,
}
