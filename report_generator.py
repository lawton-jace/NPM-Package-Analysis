"""
Report Generator Module
Generates HTML dashboard reports for NPM package analysis
"""

import os
import json
from datetime import datetime
from typing import Dict, List


class ReportGenerator:
    """Generates comprehensive HTML reports"""
    
    def __init__(self, output_dir: str = '.'):
        """
        Initialize report generator
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_dashboard(self, 
                          metadata: Dict,
                          file_analysis: Dict,
                          file_hashes: Dict,
                          diff_result: Dict = None,
                          old_metadata: Dict = None) -> str:
        """
        Generate comprehensive HTML dashboard
        
        Args:
            metadata: Package metadata
            file_analysis: File analysis results
            file_hashes: File hash dictionary
            diff_result: Optional version diff results
            old_metadata: Optional old version metadata
            
        Returns:
            Path to generated HTML file
        """
        html = self._generate_html_header(metadata)
        html += self._generate_metadata_section(metadata)
        html += self._generate_file_statistics_section(file_analysis)
        html += self._generate_javascript_modules_section(file_analysis)
        html += self._generate_file_types_section(file_analysis)
        html += self._generate_largest_files_section(file_analysis)
        html += self._generate_hash_section(file_hashes, metadata)
        
        if diff_result and old_metadata:
            html += self._generate_version_diff_section(diff_result, old_metadata, metadata)
        
        html += self._generate_html_footer()
        
        # Save to file
        safe_name = metadata['name'].replace('/', '_').replace('@', '')
        filename = f"{safe_name}-{metadata['version']}-report.html"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"\nReport generated: {filepath}")
        return filepath
    
    def _generate_html_header(self, metadata: Dict) -> str:
        """Generate HTML header with styles"""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NPM Package Analysis - {metadata['name']} v{metadata['version']}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 15px;
            margin-bottom: 30px;
            font-size: 2.5em;
        }}
        
        h2 {{
            color: #34495e;
            margin-top: 40px;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #ecf0f1;
            font-size: 1.8em;
        }}
        
        h3 {{
            color: #7f8c8d;
            margin-top: 25px;
            margin-bottom: 15px;
            font-size: 1.3em;
        }}
        
        .metadata-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        
        .metadata-item {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            border-left: 4px solid #3498db;
        }}
        
        .metadata-label {{
            font-weight: bold;
            color: #7f8c8d;
            font-size: 0.9em;
            text-transform: uppercase;
            margin-bottom: 5px;
        }}
        
        .metadata-value {{
            color: #2c3e50;
            font-size: 1.1em;
            word-break: break-word;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 25px 0;
        }}
        
        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        
        .stat-value {{
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            font-size: 0.9em;
            opacity: 0.9;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: white;
        }}
        
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ecf0f1;
        }}
        
        th {{
            background: #34495e;
            color: white;
            font-weight: 600;
            position: sticky;
            top: 0;
        }}
        
        tr:hover {{
            background: #f8f9fa;
        }}
        
        .hash-value {{
            font-family: 'Courier New', monospace;
            font-size: 0.85em;
            background: #ecf0f1;
            padding: 4px 8px;
            border-radius: 3px;
            word-break: break-all;
        }}
        
        .badge {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: 600;
            margin: 2px;
        }}
        
        .badge-success {{ background: #2ecc71; color: white; }}
        .badge-warning {{ background: #f39c12; color: white; }}
        .badge-danger {{ background: #e74c3c; color: white; }}
        .badge-info {{ background: #3498db; color: white; }}
        
        .alert {{
            padding: 15px 20px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid;
        }}
        
        .alert-success {{
            background: #d4edda;
            border-color: #28a745;
            color: #155724;
        }}
        
        .alert-warning {{
            background: #fff3cd;
            border-color: #ffc107;
            color: #856404;
        }}
        
        .alert-danger {{
            background: #f8d7da;
            border-color: #dc3545;
            color: #721c24;
        }}
        
        .progress-bar {{
            width: 100%;
            height: 30px;
            background: #ecf0f1;
            border-radius: 15px;
            overflow: hidden;
            margin: 10px 0;
        }}
        
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #3498db, #2ecc71);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            transition: width 0.3s ease;
        }}
        
        .file-list {{
            max-height: 400px;
            overflow-y: auto;
            border: 1px solid #ecf0f1;
            border-radius: 5px;
            padding: 10px;
            background: #f8f9fa;
        }}
        
        .file-item {{
            padding: 8px;
            margin: 4px 0;
            background: white;
            border-radius: 3px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        code {{
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }}
        
        .timestamp {{
            color: #7f8c8d;
            font-size: 0.9em;
            text-align: right;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ecf0f1;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📦 NPM Package Analysis Dashboard</h1>
        <div class="alert alert-info">
            <strong>Package:</strong> {metadata['name']} | 
            <strong>Version:</strong> {metadata['version']} | 
            <strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
"""
    
    def _generate_metadata_section(self, metadata: Dict) -> str:
        """Generate metadata section"""
        html = '<h2>📋 Package Metadata</h2>\n<div class="metadata-grid">\n'
        
        fields = [
            ('Name', metadata.get('name', 'Unknown')),
            ('Version', metadata.get('version', 'Unknown')),
            ('Author', metadata.get('author', 'Unknown')),
            ('License', metadata.get('license', 'Unknown')),
            ('Description', metadata.get('description', 'No description')),
            ('Homepage', metadata.get('homepage', 'N/A')),
            ('Repository', metadata.get('repository', 'N/A')),
            ('NPM Tarball Hash', metadata.get('npm_tarball_hash', 'N/A'))
        ]
        
        for label, value in fields:
            html += f'''
            <div class="metadata-item">
                <div class="metadata-label">{label}</div>
                <div class="metadata-value">{self._escape_html(str(value))}</div>
            </div>
'''
        
        html += '</div>\n'
        
        # Dependencies
        if metadata.get('dependencies'):
            html += '<h3>Dependencies</h3>\n<ul>\n'
            for dep, ver in list(metadata['dependencies'].items())[:10]:
                html += f'<li><code>{dep}</code>: {ver}</li>\n'
            if len(metadata['dependencies']) > 10:
                html += f'<li><em>... and {len(metadata["dependencies"]) - 10} more</em></li>\n'
            html += '</ul>\n'
        
        return html
    
    def _generate_file_statistics_section(self, analysis: Dict) -> str:
        """Generate file statistics section"""
        stats = analysis.get('statistics', {})
        
        html = '<h2>📊 File Statistics</h2>\n<div class="stats-grid">\n'
        
        stat_items = [
            ('Total Files', analysis.get('total_files', 0)),
            ('JavaScript Files', stats.get('js_files', 0)),
            ('TypeScript Files', stats.get('ts_files', 0)),
            ('Config Files', stats.get('config_files', 0)),
            ('Test Files', stats.get('test_files', 0)),
            ('Total Size', f"{stats.get('total_size_mb', 0):.2f} MB")
        ]
        
        for label, value in stat_items:
            html += f'''
            <div class="stat-card">
                <div class="stat-value">{value}</div>
                <div class="stat-label">{label}</div>
            </div>
'''
        
        html += '</div>\n'
        return html
    
    def _generate_javascript_modules_section(self, analysis: Dict) -> str:
        """Generate JavaScript modules section"""
        js_files = analysis.get('javascript_sources', [])
        ts_files = analysis.get('typescript_sources', [])
        
        html = '<h2>🔧 JavaScript/TypeScript Modules</h2>\n'
        
        if js_files:
            html += f'<h3>JavaScript Files ({len(js_files)})</h3>\n<div class="file-list">\n'
            for filepath in js_files[:50]:  # Limit to 50
                size = analysis.get('file_sizes', {}).get(filepath, 0)
                html += f'<div class="file-item"><code>{self._escape_html(filepath)}</code><span>{self._format_size(size)}</span></div>\n'
            if len(js_files) > 50:
                html += f'<div class="file-item"><em>... and {len(js_files) - 50} more files</em></div>\n'
            html += '</div>\n'
        
        if ts_files:
            html += f'<h3>TypeScript Files ({len(ts_files)})</h3>\n<div class="file-list">\n'
            for filepath in ts_files[:50]:
                size = analysis.get('file_sizes', {}).get(filepath, 0)
                html += f'<div class="file-item"><code>{self._escape_html(filepath)}</code><span>{self._format_size(size)}</span></div>\n'
            if len(ts_files) > 50:
                html += f'<div class="file-item"><em>... and {len(ts_files) - 50} more files</em></div>\n'
            html += '</div>\n'
        
        return html
    
    def _generate_file_types_section(self, analysis: Dict) -> str:
        """Generate file types section"""
        html = '<h2>📁 File Types Distribution</h2>\n<table>\n'
        html += '<thead><tr><th>Extension</th><th>Count</th><th>Percentage</th></tr></thead>\n<tbody>\n'
        
        total = analysis.get('total_files', 1)
        extensions = sorted(
            analysis.get('by_extension', {}).items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        for ext, count in extensions[:20]:
            percentage = (count / total * 100) if total > 0 else 0
            html += f'<tr><td><code>{self._escape_html(ext)}</code></td><td>{count}</td><td>{percentage:.1f}%</td></tr>\n'
        
        html += '</tbody>\n</table>\n'
        return html
    
    def _generate_largest_files_section(self, analysis: Dict) -> str:
        """Generate largest files section"""
        largest = analysis.get('largest_files', [])[:20]
        
        html = '<h2>📈 Largest Files</h2>\n<table>\n'
        html += '<thead><tr><th>File</th><th>Size</th></tr></thead>\n<tbody>\n'
        
        for filepath, size in largest:
            html += f'<tr><td><code>{self._escape_html(filepath)}</code></td><td>{self._format_size(size)}</td></tr>\n'
        
        html += '</tbody>\n</table>\n'
        return html
    
    def _generate_hash_section(self, file_hashes: Dict, metadata: Dict) -> str:
        """Generate file hashes section"""
        html = '<h2>🔐 File Hashes</h2>\n'
        
        # Package hash verification
        expected_hash = metadata.get('npm_tarball_hash', '')
        if expected_hash:
            html += f'<div class="alert alert-info"><strong>NPM Package Hash (SHA1):</strong> <code>{expected_hash}</code></div>\n'
        
        html += f'<p>Showing hashes for {len(file_hashes)} files. First 30 displayed:</p>\n'
        html += '<table>\n<thead><tr><th>File</th><th>SHA256 Hash</th></tr></thead>\n<tbody>\n'
        
        count = 0
        for filepath, hashes in sorted(file_hashes.items()):
            if count >= 30:
                break
            sha256 = hashes.get('sha256', 'N/A')
            html += f'<tr><td><code>{self._escape_html(filepath)}</code></td><td><span class="hash-value">{sha256}</span></td></tr>\n'
            count += 1
        
        html += '</tbody>\n</table>\n'
        return html
    
    def _generate_version_diff_section(self, diff: Dict, old_meta: Dict, new_meta: Dict) -> str:
        """Generate version comparison section"""
        html = '<h2>🔄 Version Comparison</h2>\n'
        html += f'<p>Comparing <strong>{old_meta["version"]}</strong> → <strong>{new_meta["version"]}</strong></p>\n'
        
        summary = diff.get('summary', {})
        
        html += '<div class="stats-grid">\n'
        html += f'<div class="stat-card" style="background: linear-gradient(135deg, #2ecc71, #27ae60);"><div class="stat-value">{summary.get("total_added", 0)}</div><div class="stat-label">Files Added</div></div>\n'
        html += f'<div class="stat-card" style="background: linear-gradient(135deg, #e74c3c, #c0392b);"><div class="stat-value">{summary.get("total_removed", 0)}</div><div class="stat-label">Files Removed</div></div>\n'
        html += f'<div class="stat-card" style="background: linear-gradient(135deg, #f39c12, #e67e22);"><div class="stat-value">{summary.get("total_modified", 0)}</div><div class="stat-label">Files Modified</div></div>\n'
        html += f'<div class="stat-card" style="background: linear-gradient(135deg, #3498db, #2980b9);"><div class="stat-value">{summary.get("total_unchanged", 0)}</div><div class="stat-label">Files Unchanged</div></div>\n'
        html += '</div>\n'
        
        # JavaScript changes
        js_changes = diff.get('javascript_changes', {})
        if js_changes.get('total_js_changes', 0) > 0:
            html += '<h3>JavaScript/TypeScript Changes</h3>\n'
            html += f'<p><span class="badge badge-success">{js_changes.get("new_modules", 0)} new</span> '
            html += f'<span class="badge badge-danger">{js_changes.get("deleted_modules", 0)} deleted</span> '
            html += f'<span class="badge badge-warning">{js_changes.get("updated_modules", 0)} modified</span></p>\n'
        
        # Size comparison
        if 'size_comparison' in diff:
            size_comp = diff['size_comparison']
            html += '<h3>Package Size</h3>\n'
            html += f'<p>Old: <strong>{size_comp["old_size_mb"]:.2f} MB</strong> → New: <strong>{size_comp["new_size_mb"]:.2f} MB</strong> '
            
            if size_comp['increased']:
                html += f'(<span class="badge badge-warning">+{size_comp["percent_change"]:.1f}%</span>)</p>\n'
            else:
                html += f'(<span class="badge badge-success">{size_comp["percent_change"]:.1f}%</span>)</p>\n'
        
        # Important changes
        important = diff.get('important_changes', [])
        if important:
            html += '<h3>Important Changes</h3>\n'
            for change in important:
                severity = change.get('severity', 'info')
                badge_class = {'high': 'danger', 'medium': 'warning', 'low': 'info'}.get(severity, 'info')
                html += f'<div class="alert alert-{badge_class}"><strong>{change.get("description", "")}</strong></div>\n'
        
        return html
    
    def _generate_html_footer(self) -> str:
        """Generate HTML footer"""
        return '''
        <div class="timestamp">
            Report generated by NPM Package Analyzer
        </div>
    </div>
</body>
</html>
'''
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters"""
        return (str(text)
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#39;'))
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
