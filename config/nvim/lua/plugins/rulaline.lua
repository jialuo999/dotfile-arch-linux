return {
   
  "nvim-lualine/lualine.nvim",
  dependencies = { "nvim-tree/nvim-web-devicons" },
  config = function()
    local desktop = (vim.env.XDG_CURRENT_DESKTOP or ""):lower()
    local is_niri = (":" .. desktop .. ":"):find(":niri:", 1, true) ~= nil

    local lualine = require("lualine")
    local palette_path = vim.env.HOME .. "/.cache/wal/colors.sh"
    local required = { "background", "foreground", "color1", "color2", "color3", "color4", "color8" }

    local function read_palette()
      local file = io.open(palette_path, "r")
      if not file then
        return
      end
      local content = file:read("*a")
      file:close()
      local colors = {}
      for key, hex in content:gmatch("([a-z0-9]+)='(#%x+)'") do
        colors[key] = hex
      end
      for _, key in ipairs(required) do
        if not colors[key] or #colors[key] ~= 7 then
          return
        end
      end
      return content
    end

    local palette = read_palette()
    lualine.setup({
      options = {
        theme = function()
            if is_niri and read_palette() then
                return "pywal"
            end
            return "auto"
        end,

        globalstatus = true,--横跨屏幕
        --符号效果
        component_separators = { left = '', right = ''},
        section_separators = { left = '', right = ''},
      },
    })

    -- Poll the small file so both in-place writes and atomic replacements are picked up.
    if not is_niri then
      return  
    end

    local timer = vim.uv.new_timer()
    timer:start(1000, 1000, vim.schedule_wrap(function()
      local next_palette = read_palette()
      if next_palette and next_palette ~= palette then
        palette = next_palette
        lualine.setup()
        lualine.refresh()
      end
    end))
    vim.api.nvim_create_autocmd("VimLeavePre", {
      once = true,
      callback = function()
        timer:stop()
        timer:close()
      end,
    })
  end,
}
