"""
Hash Calculator Module
Calculates cryptographic hashes for files
"""

import hashlib
import os
from typing import Dict, List


class HashCalculator:
    """Handles hash calculation for files"""
    
    BUFFER_SIZE = 65536  # 64KB chunks
    
    @staticmethod
    def calculate_file_hash(filepath: str, algorithm: str = 'sha256') -> str:
        """
        Calculate hash of a single file
        
        Args:
            filepath: Path to the file
            algorithm: Hash algorithm to use (sha256, sha1, md5)
            
        Returns:
            Hex digest of the file hash
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If algorithm is unsupported
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        
        # Get the hash function
        try:
            hash_func = hashlib.new(algorithm)
        except ValueError:
            raise ValueError(f"Unsupported hash algorithm: {algorithm}")
        
        try:
            with open(filepath, 'rb') as f:
                while True:
                    data = f.read(HashCalculator.BUFFER_SIZE)
                    if not data:
                        break
                    hash_func.update(data)
            
            return hash_func.hexdigest()
        except Exception as e:
            print(f"Error hashing {filepath}: {e}")
            return ''
    
    @staticmethod
    def calculate_directory_hashes(directory: str, file_list: List[str] = None,
                                   algorithms: List[str] = None) -> Dict[str, Dict[str, str]]:
        """
        Calculate hashes for all files in a directory
        
        Args:
            directory: Root directory path
            file_list: Optional list of relative file paths to hash
            algorithms: List of hash algorithms to use (defaults to ['sha256'])
            
        Returns:
            Dictionary mapping file paths to hash dictionaries
            Format: {filepath: {algorithm: hash_value}}
        """
        if algorithms is None:
            algorithms = ['sha256']
        
        # Get file list if not provided
        if file_list is None:
            file_list = []
            for root, dirs, files in os.walk(directory):
                if 'node_modules' in dirs:
                    dirs.remove('node_modules')
                for filename in files:
                    full_path = os.path.join(root, filename)
                    rel_path = os.path.relpath(full_path, directory)
                    file_list.append(rel_path)
        
        results = {}
        total_files = len(file_list)
        
        for idx, rel_path in enumerate(file_list, 1):
            full_path = os.path.join(directory, rel_path)
            
            if not os.path.exists(full_path):
                print(f"Skipping non-existent file: {rel_path}")
                continue
            
            if os.path.isdir(full_path):
                continue
            
            # Calculate hashes for each algorithm
            file_hashes = {}
            for algorithm in algorithms:
                try:
                    file_hashes[algorithm] = HashCalculator.calculate_file_hash(full_path, algorithm)
                except Exception as e:
                    print(f"Error hashing {rel_path} with {algorithm}: {e}")
                    file_hashes[algorithm] = None
            
            results[rel_path] = file_hashes
            
            if idx % 50 == 0 or idx == total_files:
                print(f"Hashed {idx}/{total_files} files...")
        
        return results
    
    @staticmethod
    def calculate_combined_hash(hashes: Dict[str, Dict[str, str]], 
                               algorithm: str = 'sha256') -> str:
        """
        Calculate a combined hash of all file hashes (for version comparison)
        
        Args:
            hashes: Dictionary of file hashes
            algorithm: Hash algorithm to use
            
        Returns:
            Combined hash digest
        """
        hash_func = hashlib.new(algorithm)
        
        # Sort files for consistent ordering
        sorted_files = sorted(hashes.keys())
        
        for filepath in sorted_files:
            if algorithm in hashes[filepath] and hashes[filepath][algorithm]:
                # Combine filepath and hash for uniqueness
                data = f"{filepath}:{hashes[filepath][algorithm]}".encode('utf-8')
                hash_func.update(data)
        
        return hash_func.hexdigest()
    
    @staticmethod
    def verify_package_hash(expected_hash: str, calculated_hash: str) -> bool:
        """
        Verify if calculated hash matches expected hash
        
        Args:
            expected_hash: Expected hash from package metadata
            calculated_hash: Calculated hash value
            
        Returns:
            True if hashes match, False otherwise
        """
        if not expected_hash or not calculated_hash:
            return False
        
        return expected_hash.lower() == calculated_hash.lower()
