# Quick Start Guide - NPM Package Analyzer

## Installation (2 minutes)

1. Open Command Prompt in your project directory:
```cmd
cd C:\Users\lawto\OneDrive\Documents\Projects\NPM Package JavaScript
```

2. Install dependencies:
```cmd
pip install -r requirements.txt
```

## Your First Analysis (30 seconds)

Analyze the popular "lodash" package:

```cmd
python main.py analyze lodash
```

This will:
1. Download the latest version of lodash
2. Extract and analyze all files
3. Calculate hashes for every file
4. Generate an HTML dashboard in the `reports` folder

## View Results

Open the generated HTML file in the `reports` directory. It will be named something like:
`lodash-4.17.21-report.html`

Just double-click it to open in your browser!

## Compare Versions

Want to see what changed between versions?

```cmd
python main.py analyze lodash --version 4.17.21 --compare-with 4.17.20
```

The dashboard will show:
- Files added
- Files removed
- Files modified
- JavaScript module changes
- Size differences

## Test It Works

Run the test suite:

```cmd
python -m unittest discover -p "test_*.py"
```

If all tests pass, you're good to go!

## Common Commands

```cmd
# Analyze latest version
python main.py analyze <package-name>

# Analyze specific version
python main.py analyze <package-name> --version 1.2.3

# Compare versions
python main.py analyze <package-name> --version 1.2.3 --compare-with 1.2.2

# List available versions
python main.py list-versions <package-name>
```

## What You Get

Every analysis produces an HTML dashboard with:

✅ Package metadata (author, license, dependencies)
✅ File statistics (counts, sizes, types)
✅ All JavaScript/TypeScript modules
✅ SHA256 hashes for every file
✅ File type distribution charts
✅ Largest files list
✅ Version comparison (if comparing)

## Example Packages to Try

```cmd
# Popular packages
python main.py analyze react
python main.py analyze express
python main.py analyze axios
python main.py analyze moment

# With version comparison
python main.py analyze react --version 18.2.0 --compare-with 18.1.0
```

## Troubleshooting

**"Package not found"**
- Check spelling of package name
- Verify it exists on npmjs.com

**"No module named 'requests'"**
- Run: `pip install -r requirements.txt`

**Permission errors**
- Run Command Prompt as Administrator

## Directory Structure

After running, you'll have:

```
Your Project Directory/
├── main.py                  # Main script
├── package_downloader.py    # Downloads packages
├── package_extractor.py     # Extracts tarballs
├── hash_calculator.py       # Calculates hashes
├── file_analyzer.py         # Analyzes files
├── version_diff.py          # Compares versions
├── report_generator.py      # Creates dashboards
├── test_*.py                # Unit tests
├── requirements.txt         # Dependencies
├── README.md                # Full documentation
├── npm_cache/              # Downloaded packages (cached)
└── reports/                # Generated HTML dashboards
```

## Next Steps

1. Try analyzing a package you're interested in
2. Compare different versions to see what changed
3. Check out the full README.md for advanced features
4. Run the tests to see the code quality

That's it! You're ready to analyze NPM packages. 🚀
