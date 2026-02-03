#!/usr/bin/env python3
"""
Binary String Replacement Tool
Replaces occurrences of "система" with "Egor2000" in libx.so

This script finds and replaces all occurrences of the search string in a binary file,
handling different encodings and ensuring the replacement maintains file integrity.
"""

import sys
import os
import shutil
from datetime import datetime


def find_and_replace_binary(filename, search_str, replace_str, backup=True):
    """
    Find and replace all occurrences of search_str with replace_str in a binary file.
    
    Args:
        filename: Path to the binary file
        search_str: String to search for
        replace_str: String to replace with
        backup: Whether to create a backup before modification
    
    Returns:
        Number of replacements made
    """
    
    # Read the entire file
    with open(filename, 'rb') as f:
        data = bytearray(f.read())
    
    original_size = len(data)
    
    # Try different encodings
    encodings_to_try = [
        ('UTF-8', search_str.encode('utf-8'), replace_str.encode('utf-8')),
        ('CP1251', search_str.encode('cp1251'), replace_str.encode('cp1251')),
    ]
    
    total_replacements = 0
    
    for encoding_name, search_bytes, replace_bytes in encodings_to_try:
        # Check if replacement would change file size
        if len(search_bytes) != len(replace_bytes):
            print(f"⚠️  Warning: {encoding_name} encoding - search and replace strings have different byte lengths!")
            print(f"   Search: {len(search_bytes)} bytes, Replace: {len(replace_bytes)} bytes")
            print(f"   This would corrupt the binary file. Padding/truncating replacement string.")
            
            # Pad or truncate to match length
            if len(replace_bytes) < len(search_bytes):
                # Pad with null bytes
                replace_bytes = replace_bytes + b'\x00' * (len(search_bytes) - len(replace_bytes))
            else:
                # Truncate
                replace_bytes = replace_bytes[:len(search_bytes)]
        
        # Find all occurrences
        positions = []
        offset = 0
        while True:
            pos = data.find(search_bytes, offset)
            if pos == -1:
                break
            positions.append(pos)
            offset = pos + 1
        
        if positions:
            print(f"\n✓ Found {len(positions)} occurrence(s) in {encoding_name} encoding:")
            print(f"  Search bytes: {search_bytes.hex()}")
            print(f"  Replace bytes: {replace_bytes.hex()}")
            print(f"  Positions: {positions[:10]}" + (" ..." if len(positions) > 10 else ""))
            
            # Create backup if requested
            if backup and total_replacements == 0:
                backup_name = f"{filename}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                shutil.copy2(filename, backup_name)
                print(f"\n  Backup created: {backup_name}")
            
            # Perform replacements (iterate in reverse to maintain positions)
            for pos in reversed(positions):
                data[pos:pos + len(search_bytes)] = replace_bytes
                total_replacements += 1
        else:
            print(f"\n  No occurrences found in {encoding_name} encoding")
    
    # Verify size hasn't changed
    if len(data) != original_size:
        print(f"\n❌ ERROR: File size changed! Original: {original_size}, New: {len(data)}")
        return 0
    
    # Write back to file if replacements were made
    if total_replacements > 0:
        with open(filename, 'wb') as f:
            f.write(data)
        print(f"\n✓ Successfully wrote changes to {filename}")
        print(f"  Total replacements: {total_replacements}")
    else:
        print(f"\n  No replacements needed - string not found in file")
    
    return total_replacements


def main():
    filename = 'libx.so'
    search_string = 'система'
    replace_string = 'Egor2000'
    
    print("=" * 70)
    print("Binary String Replacement Tool")
    print("=" * 70)
    print(f"File: {filename}")
    print(f"Search for: '{search_string}'")
    print(f"Replace with: '{replace_string}'")
    print("=" * 70)
    
    # Check if file exists
    if not os.path.exists(filename):
        print(f"\n❌ ERROR: File '{filename}' not found!")
        return 1
    
    # Get file info
    file_size = os.path.getsize(filename)
    print(f"\nFile size: {file_size:,} bytes ({file_size / 1024 / 1024:.2f} MB)")
    
    # Perform replacement
    try:
        replacements = find_and_replace_binary(filename, search_string, replace_string)
        
        if replacements > 0:
            print("\n" + "=" * 70)
            print("✓ Replacement completed successfully!")
            print("=" * 70)
            return 0
        else:
            print("\n" + "=" * 70)
            print("ℹ️  No changes made - search string not found in file")
            print("=" * 70)
            return 0
    
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
