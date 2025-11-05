"""
Unit tests for hash_calculator module
"""

import unittest
import os
import tempfile
import shutil
from hash_calculator import HashCalculator


class TestHashCalculator(unittest.TestCase):
    """Test cases for HashCalculator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        
        # Create test files
        self.test_file1 = os.path.join(self.test_dir, 'test1.txt')
        with open(self.test_file1, 'w') as f:
            f.write('Hello, World!')
        
        self.test_file2 = os.path.join(self.test_dir, 'test2.txt')
        with open(self.test_file2, 'w') as f:
            f.write('Another test file')
        
        # Create a subdirectory with a file
        self.sub_dir = os.path.join(self.test_dir, 'subdir')
        os.makedirs(self.sub_dir)
        self.test_file3 = os.path.join(self.sub_dir, 'test3.txt')
        with open(self.test_file3, 'w') as f:
            f.write('File in subdirectory')
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_calculate_file_hash_sha256(self):
        """Test SHA256 hash calculation"""
        hash_value = HashCalculator.calculate_file_hash(self.test_file1, 'sha256')
        
        self.assertIsInstance(hash_value, str)
        self.assertEqual(len(hash_value), 64)  # SHA256 is 64 hex chars
        # Known SHA256 of "Hello, World!"
        expected = 'dffd6021bb2bd5b0af676290809ec3a53191dd81c7f70a4b28688a362182986f'
        self.assertEqual(hash_value, expected)
    
    def test_calculate_file_hash_sha1(self):
        """Test SHA1 hash calculation"""
        hash_value = HashCalculator.calculate_file_hash(self.test_file1, 'sha1')
        
        self.assertIsInstance(hash_value, str)
        self.assertEqual(len(hash_value), 40)  # SHA1 is 40 hex chars
    
    def test_calculate_file_hash_md5(self):
        """Test MD5 hash calculation"""
        hash_value = HashCalculator.calculate_file_hash(self.test_file1, 'md5')
        
        self.assertIsInstance(hash_value, str)
        self.assertEqual(len(hash_value), 32)  # MD5 is 32 hex chars
    
    def test_calculate_file_hash_invalid_algorithm(self):
        """Test error with invalid algorithm"""
        with self.assertRaises(ValueError):
            HashCalculator.calculate_file_hash(self.test_file1, 'invalid_algo')
    
    def test_calculate_file_hash_nonexistent_file(self):
        """Test error with nonexistent file"""
        with self.assertRaises(FileNotFoundError):
            HashCalculator.calculate_file_hash('/nonexistent/file.txt', 'sha256')
    
    def test_calculate_directory_hashes_default(self):
        """Test calculating hashes for directory with default settings"""
        hashes = HashCalculator.calculate_directory_hashes(self.test_dir)
        
        self.assertIsInstance(hashes, dict)
        self.assertGreater(len(hashes), 0)
        
        # Check that files are in results
        self.assertIn('test1.txt', hashes)
        self.assertIn('test2.txt', hashes)
        
        # Check hash structure
        for filepath, file_hashes in hashes.items():
            self.assertIn('sha256', file_hashes)
            self.assertIsInstance(file_hashes['sha256'], str)
    
    def test_calculate_directory_hashes_multiple_algorithms(self):
        """Test calculating hashes with multiple algorithms"""
        hashes = HashCalculator.calculate_directory_hashes(
            self.test_dir,
            algorithms=['sha256', 'sha1', 'md5']
        )
        
        for filepath, file_hashes in hashes.items():
            self.assertIn('sha256', file_hashes)
            self.assertIn('sha1', file_hashes)
            self.assertIn('md5', file_hashes)
    
    def test_calculate_directory_hashes_with_file_list(self):
        """Test calculating hashes with specific file list"""
        file_list = ['test1.txt', 'test2.txt']
        hashes = HashCalculator.calculate_directory_hashes(
            self.test_dir,
            file_list=file_list
        )
        
        self.assertEqual(len(hashes), 2)
        self.assertIn('test1.txt', hashes)
        self.assertIn('test2.txt', hashes)
    
    def test_calculate_directory_hashes_includes_subdirs(self):
        """Test that subdirectory files are included"""
        hashes = HashCalculator.calculate_directory_hashes(self.test_dir)
        
        # Should include file from subdirectory
        rel_path = os.path.relpath(self.test_file3, self.test_dir)
        self.assertTrue(any(rel_path in key for key in hashes.keys()))
    
    def test_calculate_combined_hash(self):
        """Test calculating combined hash"""
        hashes = {
            'file1.txt': {'sha256': 'abc123'},
            'file2.txt': {'sha256': 'def456'}
        }
        
        combined = HashCalculator.calculate_combined_hash(hashes)
        
        self.assertIsInstance(combined, str)
        self.assertEqual(len(combined), 64)  # SHA256
    
    def test_calculate_combined_hash_consistent(self):
        """Test that combined hash is consistent"""
        hashes = {
            'file1.txt': {'sha256': 'abc123'},
            'file2.txt': {'sha256': 'def456'}
        }
        
        combined1 = HashCalculator.calculate_combined_hash(hashes)
        combined2 = HashCalculator.calculate_combined_hash(hashes)
        
        self.assertEqual(combined1, combined2)
    
    def test_calculate_combined_hash_order_independent(self):
        """Test that combined hash uses sorted order"""
        hashes1 = {
            'a.txt': {'sha256': '111'},
            'b.txt': {'sha256': '222'}
        }
        
        hashes2 = {
            'b.txt': {'sha256': '222'},
            'a.txt': {'sha256': '111'}
        }
        
        combined1 = HashCalculator.calculate_combined_hash(hashes1)
        combined2 = HashCalculator.calculate_combined_hash(hashes2)
        
        self.assertEqual(combined1, combined2)
    
    def test_verify_package_hash_match(self):
        """Test package hash verification with matching hashes"""
        result = HashCalculator.verify_package_hash('abc123', 'abc123')
        self.assertTrue(result)
    
    def test_verify_package_hash_case_insensitive(self):
        """Test package hash verification is case insensitive"""
        result = HashCalculator.verify_package_hash('ABC123', 'abc123')
        self.assertTrue(result)
    
    def test_verify_package_hash_mismatch(self):
        """Test package hash verification with mismatching hashes"""
        result = HashCalculator.verify_package_hash('abc123', 'def456')
        self.assertFalse(result)
    
    def test_verify_package_hash_empty(self):
        """Test package hash verification with empty hashes"""
        result = HashCalculator.verify_package_hash('', 'abc123')
        self.assertFalse(result)
        
        result = HashCalculator.verify_package_hash('abc123', '')
        self.assertFalse(result)
    
    def test_large_file_hash(self):
        """Test hashing a larger file"""
        large_file = os.path.join(self.test_dir, 'large.txt')
        
        # Create a file larger than buffer size
        with open(large_file, 'w') as f:
            for i in range(10000):
                f.write(f'Line {i}: ' + 'x' * 100 + '\n')
        
        hash_value = HashCalculator.calculate_file_hash(large_file, 'sha256')
        
        self.assertIsInstance(hash_value, str)
        self.assertEqual(len(hash_value), 64)


if __name__ == '__main__':
    unittest.main()
