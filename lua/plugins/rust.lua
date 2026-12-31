if not require("apogee.config").pack "rust" then return {} end

-- The Rust pack points CodeLLDB at $MASON/share/lldb, but Mason uses opt/lldb.
-- Let rustaceanvim find the debugger and its bundled library together.
---@type LazySpec
return {
  "mrcjkb/rustaceanvim",
  opts = function(_, opts)
    if opts.dap then opts.dap.adapter = nil end
  end,
}
