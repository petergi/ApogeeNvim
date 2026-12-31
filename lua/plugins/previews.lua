-- Homebrew's Mermaid CLI may expect a different headless browser version
-- from the one Puppeteer has cached. Scope the browser choice to diagrams.
if vim.fn.has "mac" ~= 1 or vim.env.PUPPETEER_EXECUTABLE_PATH then return {} end
if vim.fn.executable "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ~= 1 then return {} end

---@type LazySpec
return {
  "folke/snacks.nvim",
  opts = {
    image = {
      convert = {
        mermaid = function()
          local theme = vim.o.background == "light" and "neutral" or "dark"
          local config = vim.fs.joinpath(vim.fn.stdpath "config", "lib", "mermaid-chrome.json")
          return { "-i", "{src}", "-o", "{file}", "-b", "transparent", "-t", theme, "-s", "{scale}", "-p", config }
        end,
      },
    },
  },
}
