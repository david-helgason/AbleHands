# Changes

## 0.1.0 (2026-12-22)

The first numbered version: the state in which the tool was packaged as a Claude Code plugin.

- The tool (`bin/hands`): looking, finding one control by kind and name or by identifier,
  acting under the guards, recipes that end in a check and carry a risk (`reads`, `changes`,
  `final`); a final recipe needs `--allow-final`.
- Ableton Live 12.4.17: a control script inside Live, set-up, seat plans, rendering in real time
  and through Live's own export, sounds and playing styles while playing.
- Logic Pro 13.0.1: 43 recipes and the scripts that chain them.
- WhatsApp: three recipes.
- For other Macs: `./doctor`, `./build --if-needed`, a neutral seat plan to start from, skills
  split into a short core and reference files, and a check of every recipe's form on each push.

Not proven anywhere but on one Mac. Recipes say which app version they were proven on and refuse
to run on another without `--first-run`.
