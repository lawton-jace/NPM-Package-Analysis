"""
Unit tests for version_diff module
"""

import unittest
from version_diff import VersionDiff


class TestVersionDiff(unittest.TestCase):
    """Test cases for VersionDiff class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.diff = VersionDiff()
        
        # Sample file hashes for testing
        self.old_hashes = {
            'file1.js': {'sha256': 'hash1', 'sha1': 'hash1a'},
            'file2.js': {'sha256': 'hash2', 'sha1': 'hash2a'},
            'file3.js': {'sha256': 'hash3', 'sha1': 'hash3a'},
            'removed.js': {'sha256': 'hash4', 'sha1': 'hash4a'}
        }
        
        self.new_hashes = {
            'file1.js': {'sha256': 'hash1', 'sha1': 'hash1a'},  # unchanged
            'file2.js': {'sha256': 'hash2_modified', 'sha1': 'hash2a_modified'},  # modified
            'file3.js': {'sha256': 'hash3', 'sha1': 'hash3a'},  # unchanged
            'added.js': {'sha256': 'hash5', 'sha1': 'hash5a'}  # added
        }
    
    def test_init(self):
        """Test VersionDiff initialization"""
        diff = VersionDiff()
        self.assertIsNotNone(diff)
    
    def test_compare_versions_basic(self):
        """Test basic version comparison"""
        result = self.diff.compare_versions(self.old_hashes, self.new_hashes)
        
        self.assertIn('added_files', result)
        self.assertIn('removed_files', result)
        self.assertIn('modified_files', result)
        self.assertIn('unchanged_files', result)
        self.assertIn('summary', result)
    
    def test_compare_versions_added_files(self):
        """Test detection of added files"""
        result = self.diff.compare_versions(self.old_hashes, self.new_hashes)
        
        self.assertEqual(len(result['added_files']), 1)
        self.assertIn('added.js', result['added_files'])
    
    def test_compare_versions_removed_files(self):
        """Test detection of removed files"""
        result = self.diff.compare_versions(self.old_hashes, self.new_hashes)
        
        self.assertEqual(len(result['removed_files']), 1)
        self.assertIn('removed.js', result['removed_files'])
    
    def test_compare_versions_modified_files(self):
        """Test detection of modified files"""
        result = self.diff.compare_versions(self.old_hashes, self.new_hashes)
        
        self.assertEqual(len(result['modified_files']), 1)
        self.assertIn('file2.js', result['modified_files'])
    
    def test_compare_versions_unchanged_files(self):
        """Test detection of unchanged files"""
        result = self.diff.compare_versions(self.old_hashes, self.new_hashes)
        
        self.assertEqual(len(result['unchanged_files']), 2)
        self.assertIn('file1.js', result['unchanged_files'])
        self.assertIn('file3.js', result['unchanged_files'])
    
    def test_compare_versions_summary(self):
        """Test summary statistics"""
        result = self.diff.compare_versions(self.old_hashes, self.new_hashes)
        summary = result['summary']
        
        self.assertEqual(summary['total_added'], 1)
        self.assertEqual(summary['total_removed'], 1)
        self.assertEqual(summary['total_modified'], 1)
        self.assertEqual(summary['total_unchanged'], 2)
        self.assertEqual(summary['total_changes'], 3)
    
    def test_categorize_changes_javascript(self):
        """Test categorization of JavaScript changes"""
        added = {'new.js', 'new.mjs'}
        removed = {'old.js'}
        modified = ['modified.js']
        
        categories = self.diff._categorize_changes(added, removed, modified)
        
        self.assertEqual(len(categories['javascript']['added']), 2)
        self.assertEqual(len(categories['javascript']['removed']), 1)
        self.assertEqual(len(categories['javascript']['modified']), 1)
    
    def test_categorize_changes_typescript(self):
        """Test categorization of TypeScript changes"""
        added = {'new.ts', 'new.tsx'}
        removed = {'old.ts'}
        modified = ['modified.tsx']
        
        categories = self.diff._categorize_changes(added, removed, modified)
        
        self.assertEqual(len(categories['typescript']['added']), 2)
        self.assertEqual(len(categories['typescript']['removed']), 1)
        self.assertEqual(len(categories['typescript']['modified']), 1)
    
    def test_categorize_changes_config(self):
        """Test categorization of config file changes"""
        added = {'new.json', 'config.yml'}
        removed = set()
        modified = []
        
        categories = self.diff._categorize_changes(added, removed, modified)
        
        self.assertGreater(len(categories['config']['added']), 0)
    
    def test_categorize_changes_documentation(self):
        """Test categorization of documentation changes"""
        added = {'README.md', 'CHANGELOG.txt'}
        removed = set()
        modified = []
        
        categories = self.diff._categorize_changes(added, removed, modified)
        
        self.assertEqual(len(categories['documentation']['added']), 2)
    
    def test_analyze_js_changes(self):
        """Test JavaScript-specific change analysis"""
        added = {'new.js', 'new.ts', 'style.css'}
        removed = {'old.js', 'old.md'}
        modified = ['app.js', 'README.md']
        
        js_changes = self.diff._analyze_js_changes(added, removed, modified)
        
        self.assertEqual(len(js_changes['added_sources']), 2)  # new.js and new.ts
        self.assertEqual(len(js_changes['removed_sources']), 1)  # old.js
        self.assertEqual(len(js_changes['modified_sources']), 1)  # app.js
        self.assertEqual(js_changes['new_modules'], 2)
        self.assertEqual(js_changes['deleted_modules'], 1)
        self.assertEqual(js_changes['updated_modules'], 1)
    
    def test_compare_sizes(self):
        """Test size comparison"""
        old_analysis = {'total_size_bytes': 1000}
        new_analysis = {'total_size_bytes': 1500}
        
        size_comp = self.diff._compare_sizes(old_analysis, new_analysis)
        
        self.assertEqual(size_comp['old_size_bytes'], 1000)
        self.assertEqual(size_comp['new_size_bytes'], 1500)
        self.assertEqual(size_comp['size_difference_bytes'], 500)
        self.assertEqual(size_comp['percent_change'], 50.0)
        self.assertTrue(size_comp['increased'])
    
    def test_compare_sizes_decrease(self):
        """Test size comparison with size decrease"""
        old_analysis = {'total_size_bytes': 1500}
        new_analysis = {'total_size_bytes': 1000}
        
        size_comp = self.diff._compare_sizes(old_analysis, new_analysis)
        
        self.assertEqual(size_comp['size_difference_bytes'], -500)
        self.assertFalse(size_comp['increased'])
        self.assertLess(size_comp['percent_change'], 0)
    
    def test_get_first_hash_sha256(self):
        """Test getting first hash (SHA256 priority)"""
        hash_dict = {'sha256': 'hash256', 'sha1': 'hash1', 'md5': 'hashmd5'}
        
        result = self.diff._get_first_hash(hash_dict)
        
        self.assertEqual(result, 'hash256')
    
    def test_get_first_hash_fallback(self):
        """Test hash fallback order"""
        hash_dict = {'sha1': 'hash1', 'md5': 'hashmd5'}
        
        result = self.diff._get_first_hash(hash_dict)
        
        self.assertEqual(result, 'hash1')
    
    def test_get_first_hash_empty(self):
        """Test getting first hash from empty dict"""
        hash_dict = {}
        
        result = self.diff._get_first_hash(hash_dict)
        
        self.assertEqual(result, '')
    
    def test_get_important_changes_new_modules(self):
        """Test identification of important changes - new modules"""
        diff_result = {
            'javascript_changes': {
                'new_modules': 5,
                'added_sources': ['new1.js', 'new2.js', 'new3.js', 'new4.js', 'new5.js']
            }
        }
        
        important = self.diff.get_important_changes(diff_result)
        
        self.assertGreater(len(important), 0)
        self.assertEqual(important[0]['type'], 'new_modules')
        self.assertEqual(important[0]['severity'], 'high')
    
    def test_get_important_changes_deleted_modules(self):
        """Test identification of important changes - deleted modules"""
        diff_result = {
            'javascript_changes': {
                'deleted_modules': 3,
                'removed_sources': ['old1.js', 'old2.js', 'old3.js']
            }
        }
        
        important = self.diff.get_important_changes(diff_result)
        
        self.assertGreater(len(important), 0)
        found_deleted = any(change['type'] == 'deleted_modules' for change in important)
        self.assertTrue(found_deleted)
    
    def test_get_important_changes_size_change(self):
        """Test identification of important changes - significant size change"""
        diff_result = {
            'javascript_changes': {},
            'size_comparison': {
                'percent_change': 25.0,
                'increased': True
            }
        }
        
        important = self.diff.get_important_changes(diff_result)
        
        # Should flag size changes > 10%
        found_size = any(change['type'] == 'size_change' for change in important)
        self.assertTrue(found_size)
    
    def test_get_important_changes_small_size_change(self):
        """Test that small size changes are not flagged"""
        diff_result = {
            'javascript_changes': {},
            'size_comparison': {
                'percent_change': 5.0,
                'increased': True
            }
        }
        
        important = self.diff.get_important_changes(diff_result)
        
        # Should not flag size changes < 10%
        found_size = any(change['type'] == 'size_change' for change in important)
        self.assertFalse(found_size)
    
    def test_empty_comparison(self):
        """Test comparison with empty versions"""
        result = self.diff.compare_versions({}, {})
        
        self.assertEqual(len(result['added_files']), 0)
        self.assertEqual(len(result['removed_files']), 0)
        self.assertEqual(len(result['modified_files']), 0)
        self.assertEqual(result['summary']['total_changes'], 0)
    
    def test_identical_versions(self):
        """Test comparison of identical versions"""
        result = self.diff.compare_versions(self.old_hashes, self.old_hashes)
        
        self.assertEqual(len(result['added_files']), 0)
        self.assertEqual(len(result['removed_files']), 0)
        self.assertEqual(len(result['modified_files']), 0)
        self.assertGreater(len(result['unchanged_files']), 0)


if __name__ == '__main__':
    unittest.main()
