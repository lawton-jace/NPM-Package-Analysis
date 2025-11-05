"""
Code Diff Module
Generates visual diffs for source code files between package versions
"""

import os
import difflib
from typing import Dict, List, Tuple, Optional


class CodeDiff:
    """Handles generation of visual diffs for source code files"""
    
    # Source code extensions to diff
    SOURCE_EXTENSIONS = {'.js', '.mjs', '.cjs', '.jsx', '.ts', '.tsx'}
    
    def __init__(self):
        """Initialize the code diff analyzer"""
        pass
    
    def generate_file_diffs(self,
                           old_package_dir: str,
                           new_package_dir: str,
                           modified_files: List[str],
                           added_files: List[str]) -> Dict[str, Dict]:
        """
        Generate diffs for all modified and added source files
        
        Args:
            old_package_dir: Path to old package directory
            new_package_dir: Path to new package directory
            modified_files: List of modified file paths
            added_files: List of added file paths
            
        Returns:
            Dictionary mapping file paths to diff information
        """
        diffs = {}
        
        # Process modified files (show diff)
        for filepath in modified_files:
            if not self._is_source_file(filepath):
                continue
            
            old_path = os.path.join(old_package_dir, filepath)
            new_path = os.path.join(new_package_dir, filepath)
            
            if os.path.exists(old_path) and os.path.exists(new_path):
                diff_info = self._generate_unified_diff(old_path, new_path, filepath)
                if diff_info:
                    diffs[filepath] = {
                        'type': 'modified',
                        'diff': diff_info,
                        'stats': self._calculate_diff_stats(diff_info)
                    }
        
        # Process added files (show full content)
        for filepath in added_files:
            if not self._is_source_file(filepath):
                continue
            
            new_path = os.path.join(new_package_dir, filepath)
            
            if os.path.exists(new_path):
                content = self._read_file_content(new_path)
                if content is not None:
                    diffs[filepath] = {
                        'type': 'added',
                        'content': content,
                        'stats': {
                            'lines_added': len(content),
                            'lines_removed': 0,
                            'lines_changed': len(content)
                        }
                    }
        
        return diffs
    
    def _is_source_file(self, filepath: str) -> bool:
        """Check if file is a source code file we should diff"""
        _, ext = os.path.splitext(filepath)
        return ext.lower() in self.SOURCE_EXTENSIONS
    
    def _read_file_content(self, filepath: str, max_lines: int = 10000) -> Optional[List[str]]:
        """
        Read file content as lines
        
        Args:
            filepath: Path to the file
            max_lines: Maximum lines to read (safety limit)
            
        Returns:
            List of lines or None if error
        """
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                lines = []
                for i, line in enumerate(f):
                    if i >= max_lines:
                        lines.append(f"... (truncated at {max_lines} lines)\n")
                        break
                    lines.append(line)
                return lines
        except Exception as e:
            print(f"Error reading {filepath}: {e}")
            return None
    
    def _generate_unified_diff(self,
                               old_path: str,
                               new_path: str,
                               filepath: str,
                               context_lines: int = 3) -> Optional[List[Dict]]:
        """
        Generate unified diff between two files
        
        Args:
            old_path: Path to old file
            new_path: Path to new file
            filepath: Relative file path for labeling
            context_lines: Number of context lines around changes
            
        Returns:
            List of diff chunks with line information
        """
        old_content = self._read_file_content(old_path)
        new_content = self._read_file_content(new_path)
        
        if old_content is None or new_content is None:
            return None
        
        # Generate unified diff
        diff_generator = difflib.unified_diff(
            old_content,
            new_content,
            fromfile=f'a/{filepath}',
            tofile=f'b/{filepath}',
            lineterm='',
            n=context_lines
        )
        
        # Parse diff into structured format
        chunks = self._parse_unified_diff(diff_generator)
        
        return chunks if chunks else None
    
    def _parse_unified_diff(self, diff_lines: List[str]) -> List[Dict]:
        """
        Parse unified diff output into structured chunks
        
        Args:
            diff_lines: Lines from unified_diff generator
            
        Returns:
            List of diff chunks with line numbers and content
        """
        chunks = []
        current_chunk = None
        old_line_num = 0
        new_line_num = 0
        
        for line in diff_lines:
            # Skip file headers
            if line.startswith('---') or line.startswith('+++'):
                continue
            
            # Chunk header: @@ -old_start,old_count +new_start,new_count @@
            if line.startswith('@@'):
                if current_chunk:
                    chunks.append(current_chunk)
                
                # Parse line numbers from header
                parts = line.split('@@')
                if len(parts) >= 2:
                    ranges = parts[1].strip().split()
                    if len(ranges) >= 2:
                        old_range = ranges[0].lstrip('-').split(',')
                        new_range = ranges[1].lstrip('+').split(',')
                        
                        old_line_num = int(old_range[0]) if old_range[0] else 0
                        new_line_num = int(new_range[0]) if new_range[0] else 0
                
                current_chunk = {
                    'old_start': old_line_num,
                    'new_start': new_line_num,
                    'lines': []
                }
                continue
            
            if current_chunk is None:
                continue
            
            # Process diff lines
            if line.startswith('-'):
                # Line removed
                current_chunk['lines'].append({
                    'type': 'removed',
                    'old_line': old_line_num,
                    'new_line': None,
                    'content': line[1:]  # Remove '-' prefix
                })
                old_line_num += 1
            elif line.startswith('+'):
                # Line added
                current_chunk['lines'].append({
                    'type': 'added',
                    'old_line': None,
                    'new_line': new_line_num,
                    'content': line[1:]  # Remove '+' prefix
                })
                new_line_num += 1
            else:
                # Context line (unchanged)
                current_chunk['lines'].append({
                    'type': 'context',
                    'old_line': old_line_num,
                    'new_line': new_line_num,
                    'content': line[1:] if line.startswith(' ') else line
                })
                old_line_num += 1
                new_line_num += 1
        
        # Add the last chunk
        if current_chunk:
            chunks.append(current_chunk)
        
        return chunks
    
    def _calculate_diff_stats(self, chunks: List[Dict]) -> Dict[str, int]:
        """
        Calculate statistics from diff chunks
        
        Args:
            chunks: Parsed diff chunks
            
        Returns:
            Dictionary with line change statistics
        """
        stats = {
            'lines_added': 0,
            'lines_removed': 0,
            'lines_changed': 0,
            'total_chunks': len(chunks)
        }
        
        for chunk in chunks:
            for line in chunk['lines']:
                if line['type'] == 'added':
                    stats['lines_added'] += 1
                elif line['type'] == 'removed':
                    stats['lines_removed'] += 1
        
        stats['lines_changed'] = stats['lines_added'] + stats['lines_removed']
        
        return stats
    
    def get_diff_summary(self, diffs: Dict[str, Dict]) -> Dict:
        """
        Get summary statistics for all diffs
        
        Args:
            diffs: Dictionary of file diffs
            
        Returns:
            Summary statistics
        """
        summary = {
            'total_files_changed': len(diffs),
            'modified_files': 0,
            'added_files': 0,
            'total_lines_added': 0,
            'total_lines_removed': 0,
            'total_lines_changed': 0,
            'files_by_extension': {}
        }
        
        for filepath, diff_info in diffs.items():
            _, ext = os.path.splitext(filepath)
            ext = ext.lower()
            
            if ext not in summary['files_by_extension']:
                summary['files_by_extension'][ext] = 0
            summary['files_by_extension'][ext] += 1
            
            if diff_info['type'] == 'modified':
                summary['modified_files'] += 1
            elif diff_info['type'] == 'added':
                summary['added_files'] += 1
            
            stats = diff_info.get('stats', {})
            summary['total_lines_added'] += stats.get('lines_added', 0)
            summary['total_lines_removed'] += stats.get('lines_removed', 0)
            summary['total_lines_changed'] += stats.get('lines_changed', 0)
        
        return summary