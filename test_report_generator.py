"""
Unit tests for report_generator module
"""

import unittest
import os
import tempfile
import shutil
from report_generator import ReportGenerator


class TestReportGenerator(unittest.TestCase):
    """Test cases for ReportGenerator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        self.generator = ReportGenerator(output_dir=self.test_dir)
        
        # Sample data for testing
        self.metadata = {
            'name': 'test-package',
            'version': '1.0.0',
            'description': 'Test package description',
            'author': 'Test Author',
            'license': 'MIT',
            'homepage': 'https://example.com',
            'repository': 'https://github.com/test/repo',
            'npm_tarball_hash': 'abc123def456',
            'dependencies': {'lodash': '^4.17.0'},
            'devDependencies': {'jest': '^27.0.0'}
        }
        
        self.file_analysis = {
            'total_files': 10,
            'javascript_sources': ['index.js', 'app.js'],
            'typescript_sources': ['types.ts'],
            'config_files': ['package.json'],
            'documentation': ['README.md'],
            'by_extension': {'.js': 5, '.ts': 2, '.md': 1, '.json': 2},
            'file_sizes': {
                'index.js': 1000,
                'app.js': 2000,
                'types.ts': 500
            },
            'largest_files': [
                ('app.js', 2000),
                ('index.js', 1000),
                ('types.ts', 500)
            ],
            'total_size_bytes': 10000,
            'statistics': {
                'js_files': 5,
                'ts_files': 2,
                'config_files': 1,
                'doc_files': 1,
                'test_files': 1,
                'source_files': 3,
                'total_size_mb': 0.01
            }
        }
        
        self.file_hashes = {
            'index.js': {'sha256': 'hash1' * 16},
            'app.js': {'sha256': 'hash2' * 16}
        }
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_init(self):
        """Test ReportGenerator initialization"""
        self.assertTrue(os.path.exists(self.test_dir))
        self.assertEqual(self.generator.output_dir, self.test_dir)
    
    def test_generate_dashboard_creates_file(self):
        """Test that dashboard generation creates HTML file"""
        report_path = self.generator.generate_dashboard(
            self.metadata,
            self.file_analysis,
            self.file_hashes
        )
        
        self.assertTrue(os.path.exists(report_path))
        self.assertTrue(report_path.endswith('.html'))
    
    def test_generate_dashboard_content(self):
        """Test that generated dashboard contains expected content"""
        report_path = self.generator.generate_dashboard(
            self.metadata,
            self.file_analysis,
            self.file_hashes
        )
        
        with open(report_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for key elements
        self.assertIn('<!DOCTYPE html>', content)
        self.assertIn(self.metadata['name'], content)
        self.assertIn(self.metadata['version'], content)
        self.assertIn(self.metadata['description'], content)
        self.assertIn(self.metadata['author'], content)
    
    def test_generate_html_header(self):
        """Test HTML header generation"""
        header = self.generator._generate_html_header(self.metadata)
        
        self.assertIn('<!DOCTYPE html>', header)
        self.assertIn('<html', header)
        self.assertIn('<head>', header)
        self.assertIn('<style>', header)
        self.assertIn(self.metadata['name'], header)
        self.assertIn(self.metadata['version'], header)
    
    def test_generate_metadata_section(self):
        """Test metadata section generation"""
        section = self.generator._generate_metadata_section(self.metadata)
        
        self.assertIn('Package Metadata', section)
        self.assertIn(self.metadata['name'], section)
        self.assertIn(self.metadata['version'], section)
        self.assertIn(self.metadata['author'], section)
        self.assertIn(self.metadata['license'], section)
    
    def test_generate_file_statistics_section(self):
        """Test file statistics section generation"""
        section = self.generator._generate_file_statistics_section(self.file_analysis)
        
        self.assertIn('File Statistics', section)
        self.assertIn('Total Files', section)
        self.assertIn('JavaScript Files', section)
        self.assertIn('TypeScript Files', section)
        self.assertIn(str(self.file_analysis['total_files']), section)
    
    def test_generate_javascript_modules_section(self):
        """Test JavaScript modules section generation"""
        section = self.generator._generate_javascript_modules_section(self.file_analysis)
        
        self.assertIn('JavaScript', section)
        for js_file in self.file_analysis['javascript_sources']:
            self.assertIn(js_file, section)
    
    def test_generate_file_types_section(self):
        """Test file types section generation"""
        section = self.generator._generate_file_types_section(self.file_analysis)
        
        self.assertIn('File Types', section)
        self.assertIn('<table>', section)
        self.assertIn('.js', section)
        self.assertIn('.ts', section)
    
    def test_generate_largest_files_section(self):
        """Test largest files section generation"""
        section = self.generator._generate_largest_files_section(self.file_analysis)
        
        self.assertIn('Largest Files', section)
        self.assertIn('app.js', section)
        self.assertIn('index.js', section)
    
    def test_generate_hash_section(self):
        """Test hash section generation"""
        section = self.generator._generate_hash_section(self.file_hashes, self.metadata)
        
        self.assertIn('File Hashes', section)
        self.assertIn(self.metadata['npm_tarball_hash'], section)
        self.assertIn('index.js', section)
    
    def test_generate_version_diff_section(self):
        """Test version diff section generation"""
        diff_result = {
            'summary': {
                'total_added': 5,
                'total_removed': 2,
                'total_modified': 3,
                'total_unchanged': 10
            },
            'javascript_changes': {
                'new_modules': 2,
                'deleted_modules': 1,
                'updated_modules': 1,
                'total_js_changes': 4
            },
            'size_comparison': {
                'old_size_bytes': 10000,
                'new_size_bytes': 12000,
                'old_size_mb': 0.01,
                'new_size_mb': 0.012,
                'size_difference_bytes': 2000,
                'size_difference_mb': 0.002,
                'percent_change': 20.0,
                'increased': True
            }
        }
        
        old_metadata = {
            'name': 'test-package',
            'version': '0.9.0'
        }
        
        section = self.generator._generate_version_diff_section(
            diff_result,
            old_metadata,
            self.metadata
        )
        
        self.assertIn('Version Comparison', section)
        self.assertIn('0.9.0', section)
        self.assertIn('1.0.0', section)
        self.assertIn('Files Added', section)
        self.assertIn('Files Removed', section)
    
    def test_generate_html_footer(self):
        """Test HTML footer generation"""
        footer = self.generator._generate_html_footer()
        
        self.assertIn('</div>', footer)
        self.assertIn('</body>', footer)
        self.assertIn('</html>', footer)
    
    def test_escape_html(self):
        """Test HTML escaping"""
        test_cases = [
            ('<script>', '&lt;script&gt;'),
            ('Test & Co', 'Test &amp; Co'),
            ('"quoted"', '&quot;quoted&quot;'),
            ("it's", 'it&#39;s'),
        ]
        
        for input_str, expected in test_cases:
            result = self.generator._escape_html(input_str)
            self.assertEqual(result, expected)
    
    def test_format_size_bytes(self):
        """Test size formatting - bytes"""
        result = self.generator._format_size(500)
        self.assertIn('500', result)
        self.assertIn('B', result)
    
    def test_format_size_kilobytes(self):
        """Test size formatting - kilobytes"""
        result = self.generator._format_size(1024)
        self.assertIn('1.0', result)
        self.assertIn('KB', result)
    
    def test_format_size_megabytes(self):
        """Test size formatting - megabytes"""
        result = self.generator._format_size(1024 * 1024)
        self.assertIn('1.0', result)
        self.assertIn('MB', result)
    
    def test_format_size_gigabytes(self):
        """Test size formatting - gigabytes"""
        result = self.generator._format_size(1024 * 1024 * 1024)
        self.assertIn('1.0', result)
        self.assertIn('GB', result)
    
    def test_generate_dashboard_with_diff(self):
        """Test dashboard generation with version diff"""
        diff_result = {
            'summary': {
                'total_added': 1,
                'total_removed': 1,
                'total_modified': 1,
                'total_unchanged': 7
            },
            'javascript_changes': {},
            'important_changes': []
        }
        
        old_metadata = {
            'name': 'test-package',
            'version': '0.9.0'
        }
        
        report_path = self.generator.generate_dashboard(
            self.metadata,
            self.file_analysis,
            self.file_hashes,
            diff_result,
            old_metadata
        )
        
        self.assertTrue(os.path.exists(report_path))
        
        with open(report_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.assertIn('Version Comparison', content)
    
    def test_safe_filename_generation(self):
        """Test that package names are safely converted to filenames"""
        metadata_scoped = {
            'name': '@scope/package-name',
            'version': '1.0.0',
            'description': '',
            'author': '',
            'license': ''
        }
        
        report_path = self.generator.generate_dashboard(
            metadata_scoped,
            self.file_analysis,
            self.file_hashes
        )
        
        # Should not contain @ or / in filename
        filename = os.path.basename(report_path)
        self.assertNotIn('@', filename)
        self.assertNotIn('/', filename)


if __name__ == '__main__':
    unittest.main()
