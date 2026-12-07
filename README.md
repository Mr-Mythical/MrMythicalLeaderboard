# Mr. Mythical: Leaderboard

> **Display top Mythic+ runs from Raider.IO directly in your keystone tooltips.**

## What Does This Addon Do?

This addon integrates leaderboard data from Raider.IO into your keystone tooltips. When you hover over any Mythic+ keystone, you'll see information about the current top run for that dungeon.

---

**❤️ Support development on [Patreon](https://www.patreon.com/c/mrmythical)** - Help keep Mr. Mythical and all our addons updated and feature-rich!

---

## Key Features

### **Leaderboard Data Integration**
When you hover over any Mythic+ keystone, the addon shows:
- **Top run details**: Key level, completion time, and score
- **Player roster**: Names, classes and specs

### **Customization Options**
- **Score display toggle**: Show or hide Mythic+ scores in tooltips
- **Roster display toggle**: Show or hide player roster information in tooltips
- **Enable/disable**: Turn the addon functionality on or off

## Download

Get the latest version from your preferred addon manager:

[Download on CurseForge](https://www.curseforge.com/wow/addons/mr-mythical-leaderboard)

[Download on Wago](https://addons.wago.io/addons/mrmythicalleaderboard)

##  Related Addons

Looking for more Mythic+ tools? Check out our companion addons:

**[Mr. Mythical: Mythic+ Rewards and Score Tooltips](https://github.com/Mr-Mythical/MrMythicalAddon)** - Enhanced keystone tooltips with detailed reward info, score calculations, and personal progress tracking.

[Download on CurseForge](https://www.curseforge.com/wow/addons/mr-mythical)

[Download on Wago](https://addons.wago.io/addons/mrmythical)

**[Mr. Mythical: Gear Check](https://github.com/Mr-Mythical/MrMythicalGearCheck)** - Comprehensive gear validation tool for detecting common gear issues and preparation problems.

[Download on CurseForge](https://www.curseforge.com/wow/addons/mr-mythical-gear-check)

[Download on Wago](https://addons.wago.io/addons/mrmythicalgearcheck)

**[Mr. Mythical: Assistant](https://github.com/Mr-Mythical/MrMythicalAssistant)** - A sophisticated unicorn companion who provides witty commentary and helpful automation for your adventures.

[Download on CurseForge](https://www.curseforge.com/wow/addons/mr-mythical-assistant)

[Download on Wago](https://addons.wago.io/addons/mrmythicalassistant)

## More Tools & Resources

Visit **[MrMythical.com](https://mrmythical.com)** for additional Mythic+ & Raid tools.

### **Want to report a bug or suggest a feature?**
Visit our [GitHub Issues](https://github.com/Mr-Mythical/MrMythicalLeaderboard/issues) page for bug reports and feature requests.

## Author

**Braunerr** - Addon developer

---

**Mr. Mythical Leaderboard - Leaderboard data integration for Mythic+ keystones.**

*Part of the Mr. Mythical addon ecosystem.*

### Refresh the leaderboard data

Regenerate the bundled snapshot from Raider.IO's explicit season and challenge
map IDs (Python 3.9+):

```sh
python3 scripts/refresh_leaderboard.py --expansion 11 --season season-mn-2
lua tests/leaderboard_smoke.lua
```

Omit `--season` to pick Raider.IO's latest started, still-active main season.
The script checks that each returned run is from the selected season and map
before replacing the snapshot. A map with no runs remains in the snapshot
without a record. If the entire dataset is empty or the feed fails, the
release stops before uploading instead of republishing stale data.

The tag workflow refreshes and tests the bundled snapshot before packaging.
The addon loads `Data/RankingsSnapshot.lua`; legacy files are excluded from
the package even if the previous publisher updates them again.
