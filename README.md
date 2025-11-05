# NPM Package Analyzer

A comprehensive Python tool for analyzing NPM packages with detailed metadata extraction, file analysis, hash calculation, version comparison, and interactive HTML dashboard generation.

## Features

- **📦 Package Download**: Download NPM packages directly from the NPM registry
- **🔍 Metadata Extraction**: Extract comprehensive package metadata including author, license, dependencies, and more
- **🔐 Hash Calculation**: Calculate SHA256 and SHA1 hashes for all files in a package
- **📊 File Analysis**: Categorize files by type (JavaScript, TypeScript, config, tests, documentation)
- **🔄 Version Comparison**: Compare two versions of a package to see added, removed, and modified files
- **💻 Visual Code Diffs**: View side-by-side diffs of source code changes with syntax highlighting
- **📈 Interactive Dashboard**: Generate beautiful HTML dashboards with collapsible sections
- **🧪 Comprehensive Tests**: Full test coverage with 112 unit tests

## 📊 Dashboard Example

Click the image below to view the full analysis dashboard:

[![NPM Package Analysis Dashboard](reports/Example.png)](reports/Example.png)

*Example dashboard showing comprehensive package comparison metrics, file changes, and security analysis*

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Windows Installation

1. Clone or download this repository to your project directory:
```cmd
cd C:\Users\lawto\OneDrive\Documents\Projects\NPM Package JavaScript
```

2. Install required dependencies:
```cmd
pip install -r requirements.txt
```

That's it! The tool is ready to use.

## Usage

The tool provides a command-line interface with multiple commands:

### Analyze a Package

Analyze the latest version of a package:

```cmd
python main.py analyze lodash
```

Analyze a specific version:

```cmd
python main.py analyze lodash --version 4.17.21
```

Compare two versions:

```cmd
python main.py analyze lodash --version 4.17.21 --compare-with 4.17.20
```

### List Available Versions

List all available versions of a package:

```cmd
python main.py list-versions lodash
```

### Advanced Options

Specify custom cache and output directories:

```cmd
python main.py analyze express --cache-dir ./my_cache --output-dir ./my_reports
```

## Output

The tool generates:

1. **HTML Dashboard** - A comprehensive, interactive report saved to the `reports` directory
2. **Console Output** - Real-time progress and summary statistics

### Dashboard Contents

The HTML dashboard includes:

- **Package Metadata**: Name, version, author, license, dependencies
- **File Statistics**: Total files, file type breakdown, size analysis
- **JavaScript/TypeScript Modules**: Detailed list of source files
- **File Types Distribution**: Visual breakdown of file extensions
- **Largest Files**: Top 20 largest files in the package
- **File Hashes**: SHA256 hashes for integrity verification
- **Version Comparison** (if comparing): 
  - Added, removed, and modified files between versions
  - **Visual Code Diffs**: Interactive, collapsible diffs showing exactly what changed in each source file
  - Line-by-line comparison with additions highlighted in green, deletions in red
  - Filter by file type (.js, .ts, etc.)
  - Expand/collapse individual files or all at once

## Module Overview

### Core Modules

1. **package_downloader.py** - Downloads packages from NPM registry
2. **package_extractor.py** - Extracts tarballs and parses metadata
3. **hash_calculator.py** - Calculates cryptographic hashes
4. **file_analyzer.py** - Analyzes file types and categorizes sources
5. **version_diff.py** - Compares different package versions
6. **code_diff.py** - Generates visual diffs for source code changes
7. **report_generator.py** - Generates HTML dashboards
8. **main.py** - Main orchestrator and CLI interface

### Test Modules

- **test_package_downloader.py** - Tests for package downloading
- **test_package_extractor.py** - Tests for package extraction
- **test_hash_calculator.py** - Tests for hash calculation
- **test_file_analyzer.py** - Tests for file analysis
- **test_version_diff.py** - Tests for version comparison
- **test_code_diff.py** - Tests for code diff generation
- **test_report_generator.py** - Tests for report generation

## Running Tests

Run all tests:

```cmd
python -m unittest discover -s . -p "test_*.py"
```

Run tests for a specific module:

```cmd
python -m unittest test_package_downloader
```

Run with verbose output:

```cmd
python -m unittest discover -v
```

## Example Workflow

Here's a complete example analyzing React:

```cmd
# List available versions
python main.py list-versions react

# Analyze the latest version
python main.py analyze react

# Compare two versions
python main.py analyze react --version 18.2.0 --compare-with 18.1.0
```

After running, open the generated HTML file in the `reports` directory to view the interactive dashboard.

## Architecture

The tool follows a modular design with clear separation of concerns:

```
main.py (Orchestrator)
    ├── PackageDownloader (Download from NPM)
    ├── PackageExtractor (Extract & parse)
    ├── HashCalculator (Calculate hashes)
    ├── FileAnalyzer (Analyze files)
    ├── VersionDiff (Compare versions)
    └── ReportGenerator (Create dashboard)
```

Each module is:
- **Independent**: Can be used standalone
- **Testable**: Has comprehensive unit tests
- **Well-documented**: Clear docstrings and comments

## Configuration

### Default Directories

- **Cache Directory**: `./npm_cache` - Downloaded packages are cached here
- **Output Directory**: `./reports` - HTML reports are saved here

These can be customized using command-line arguments.

### Hash Algorithms

By default, the tool calculates:
- SHA256 (primary)
- SHA1 (for NPM compatibility)

Additional algorithms (MD5, etc.) can be configured in the code.

## Key Features Explained

### File Type Detection

The analyzer categorizes files into:

- **JavaScript Sources**: .js, .mjs, .cjs, .jsx files
- **TypeScript Sources**: .ts, .tsx files
- **Config Files**: package.json, tsconfig.json, .eslintrc, etc.
- **Test Files**: Files in test directories or with test/spec in name
- **Documentation**: README, CHANGELOG, LICENSE files
- **Source Files**: Main implementation files (excluding tests and configs)

### Version Comparison

When comparing versions, the tool identifies:

- **Added Files**: New files in the newer version
- **Removed Files**: Files present in old version but not in new
- **Modified Files**: Files that exist in both but have different hashes
- **Unchanged Files**: Files that are identical in both versions

JavaScript-specific changes are highlighted separately.

### Hash Verification

The tool verifies package integrity by:
1. Comparing the calculated hash with NPM's published hash
2. Storing hashes for all individual files
3. Calculating a combined hash for version comparison

## Performance

The tool is optimized for performance:

- **Streaming Downloads**: Large packages are downloaded in chunks
- **Efficient Hashing**: Uses 64KB buffer for file hashing
- **Caching**: Downloaded packages are cached to avoid re-downloading
- **Progress Feedback**: Real-time console output shows progress

## Troubleshooting

### Package Not Found

If you get a "Package not found" error:
- Verify the package name is correct
- Check that the package exists on npmjs.com
- Ensure you have internet connectivity

### Permission Errors

If you encounter permission errors:
- Run the command prompt as Administrator (Windows)
- Check that you have write permissions in the project directory

### Network Issues

If downloads fail:
- Check your internet connection
- Verify you're not behind a proxy that blocks NPM registry
- Try again as it might be a temporary issue

## Technical Details

### Supported Package Formats

- NPM packages (.tgz tarballs)
- Scoped packages (@scope/package)
- All NPM registry versions

### File Size Limits

No practical limits - tested with packages up to several hundred MB.

### Browser Compatibility

Generated HTML dashboards work in all modern browsers:
- Chrome/Edge
- Firefox
- Safari
