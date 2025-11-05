# Visual Code Diff Feature Guide

## 🎨 What's New

The NPM Package Analyzer now includes **Visual Code Diffs** - an interactive way to see exactly what changed in source code between package versions!

## 📋 What You Get

When comparing two versions of a package, the dashboard now includes a dedicated **"Source Code Changes"** section that shows:

### ✨ Features

1. **Interactive Diffs**
   - Side-by-side comparison of old and new code
   - Line-by-line highlighting
   - Green highlights for additions
   - Red highlights for deletions
   - Context lines for understanding changes

2. **Collapsible Sections**
   - Each file has its own collapsible section
   - Expand only the files you care about
   - Or expand/collapse all files at once
   - Keeps the dashboard clean and navigable

3. **Smart Filtering**
   - Filter by file type (.js, .ts, .jsx, .tsx, etc.)
   - Quickly focus on specific types of changes
   - See counts for each file type

4. **Change Statistics**
   - Lines added (+) and removed (-) for each file
   - Total changes summary at the top
   - Visual indicators for new files

5. **Source Code Focus**
   - Only shows JavaScript and TypeScript files
   - Ignores documentation, configs, and other non-code files
   - Keeps you focused on what matters

## 🚀 How to Use

### Basic Usage

Compare two versions and get code diffs automatically:

```cmd
python main.py analyze lodash --version 4.17.21 --compare-with 4.17.20
```

Or use the batch script:

```cmd
analyze.bat lodash 4.17.21 4.17.20
```

### What Happens

1. The tool analyzes both versions
2. Identifies all source code files that changed
3. Generates unified diffs for each file
4. Displays them in a beautiful, interactive dashboard

### In the Dashboard

Open the generated HTML report and scroll to the **"Source Code Changes"** section:

#### Top Summary Box
```
Code Changes Summary:
15 files changed | +234 additions | -128 deletions
```

#### Filter Buttons
```
Filter by type: [All] [.js (12)] [.ts (3)]
```

#### Expand/Collapse Controls
```
[▼ Expand All] [▶ Collapse All]
```

#### File Diffs
Each file shows:
- **File name** in monospace font
- **NEW FILE** badge for added files
- **Change stats**: +lines added, -lines removed
- **Click to expand/collapse** the diff

Inside each expanded diff:
- **Line numbers** on both sides
- **+ prefix** and green background for additions
- **- prefix** and red background for deletions
- **No prefix** for context (unchanged) lines
- **Chunk headers** showing where in the file changes occur

## 📊 Example Output

### Console Output
```
Generating source code diffs...
Generated diffs for 15 source files

Source Code Changes:
  Files with diffs: 15
  Lines added: +234
  Lines removed: -128
```

### Dashboard View

```
💻 Source Code Changes

Code Changes Summary:
15 files changed | +234 additions | -128 deletions

Filter by type: [All] [.js (12)] [.ts (3)]
[▼ Expand All] [▶ Collapse All]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

▶ src/utils/string.js                    +5 -2
  [Click to expand diff]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

▶ src/components/Button.jsx    [NEW FILE]    +42
  [Click to expand full content]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

When you click on a file, it expands to show the actual diff:

```
▼ src/utils/string.js                    +5 -2

@@ -10,5 +10,8 @@
10 | 10 | export function capitalize(str) {
11 | 11 |   if (!str) return '';
12 | 12 |   return str.charAt(0).toUpperCase() + str.slice(1);
13 |    | }
   | 13 | +
   | 14 | +export function trim(str) {
   | 15 | +  return str.trim();
   | 16 | +}
```

## 🎯 Use Cases

### 1. Security Auditing
Review all code changes before upgrading a dependency:
```cmd
python main.py analyze express --version 4.18.0 --compare-with 4.17.0
```
Expand each changed file to see if anything suspicious was added.

### 2. Breaking Change Detection
See what changed in a major version update:
```cmd
python main.py analyze react --version 18.0.0 --compare-with 17.0.2
```
Look for removed functions or modified APIs.

### 3. Feature Discovery
See what's new in a minor version:
```cmd
python main.py analyze lodash --version 4.17.21 --compare-with 4.17.20
```
Find new utility functions that were added.

### 4. Bug Fix Investigation
Check what was fixed in a patch version:
```cmd
python main.py analyze axios --version 1.4.1 --compare-with 1.4.0
```
See the exact code changes that fixed issues.

### 5. Code Review
Review changes before merging into your project:
```cmd
python main.py analyze @myorg/shared-utils --version 2.1.0 --compare-with 2.0.5
```
Verify the quality of changes.

## 💡 Pro Tips

### Tip 1: Focus on Key Files
Use the collapse/expand feature strategically:
1. Click "Collapse All"
2. Expand only the files you care about
3. Review changes methodically

### Tip 2: Filter by Type
Working on TypeScript migration?
1. Click ".ts" filter
2. See only TypeScript changes
3. Verify migration progress

### Tip 3: Check New Files First
New files are marked with a green badge:
1. Look for [NEW FILE] indicators
2. These are completely new modules
3. Review them for functionality and quality

### Tip 4: Save the Report
The HTML file is standalone:
1. Share it with your team
2. Archive it for later reference
3. Compare multiple versions side-by-side

### Tip 5: Combine with Hash Verification
1. Check the hashes section for integrity
2. Then review the code diffs for content
3. Get both security and functionality insights

## 🔍 What Gets Diffed

### Included (Source Code Only)
- ✅ `.js` - JavaScript files
- ✅ `.mjs` - ES Modules
- ✅ `.cjs` - CommonJS modules
- ✅ `.jsx` - React JSX files
- ✅ `.ts` - TypeScript files
- ✅ `.tsx` - TypeScript React files

### Not Included (Non-Source)
- ❌ `.md` - Documentation
- ❌ `.json` - Config files
- ❌ `.css` - Stylesheets
- ❌ `.html` - HTML files
- ❌ `.txt` - Text files
- ❌ Any other non-code files

## ⚙️ Technical Details

### Diff Algorithm
- Uses Python's `difflib.unified_diff`
- Industry-standard unified diff format
- 3 lines of context by default
- Accurate line-by-line comparison

### Performance
- Efficient for packages of any size
- Shows up to 10,000 lines per file
- Truncates very large files with notice
- Fast rendering in browser

### Limitations
- Shows first 100 lines of new files (with continuation notice)
- Maximum 10,000 lines per file for diffing
- Diffs only work when comparing versions

## 🎨 Visual Elements

The dashboard uses:
- **GitHub-style diff colors**
  - Light green (#e6ffec) for added lines background
  - Light red (#ffebe9) for removed lines background
  - Darker shades for line content

- **Monospace fonts**
  - Courier New / Consolas
  - Easy to read code
  - Proper alignment

- **Line numbers**
  - Old line number on left
  - New line number on right
  - Empty for added/removed lines

- **Smooth animations**
  - Expand/collapse transitions
  - Hover effects
  - Professional feel

## 📈 Benefits

1. **Transparency**: See exactly what changed
2. **Security**: Audit code before upgrading
3. **Learning**: Understand how maintainers work
4. **Decision Making**: Informed upgrade decisions
5. **Documentation**: Archive of changes over time

## 🚨 Important Notes

- Diffs are **read-only** - for viewing only
- Only shows **source code** files (.js, .ts, etc.)
- Works **only when comparing** two versions
- Files are **syntax-aware** but not syntax-highlighted
- Dashboard is **completely offline** - no external dependencies

## 📚 Related Features

This feature works together with:
- **Version Diff**: Shows which files changed
- **Hash Calculation**: Verifies file integrity
- **File Analysis**: Categorizes file types
- **Package Metadata**: Provides context

## 🎓 Example Workflow

Here's a complete workflow:

```cmd
# 1. List versions
python main.py list-versions express

# 2. Compare two versions
python main.py analyze express --version 4.18.0 --compare-with 4.17.0

# 3. Open the generated HTML report
# (Look in the reports/ folder)

# 4. In the dashboard:
#    - Scroll to "Source Code Changes"
#    - Click "Expand All" to see all diffs
#    - Review each changed file
#    - Filter by .js or .ts as needed
#    - Take notes on important changes

# 5. Make an informed decision about upgrading!
```

---

**Feature Added**: November 2025  
**Total Tests**: 112 (including 17 for code diff)  
**Status**: ✅ Production Ready
