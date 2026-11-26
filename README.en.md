# Weeknote

[![test](https://github.com/wushiyi105-jpg/weeknote/workflows/test/badge.svg)](https://github.com/wushiyi105-jpg/weeknote/actions)

![usage](assets/demo.gif)

Turn a week of tasks, commits and meetings into one page before Friday ends.

## What it does

- merges the same item coming from several sources;
- flags anything untouched for 21 days as a risk;
- writes four sections (done / doing / risks / next);
- caps the body at 500 characters;
- drops any number that is not in the ledger.

## Run

```bash
pip install -e ".[dev]"
python -m weeknote seed
python -m weeknote report --week 2026-W48
python -m weeknote serve
```

## Author

shiyi · GitHub [@wushiyi105-jpg](https://github.com/wushiyi105-jpg) · wushiyi105@gmail.com
