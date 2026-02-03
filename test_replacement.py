#!/usr/bin/env python3
"""
Test script to demonstrate the binary replacement functionality.
Creates a test file with the search string and verifies replacement works.
"""

import os
import sys


def test_replacement():
    """Test the replacement functionality on a test file."""
    
    test_file = 'test_libx.so'
    search_string = 'система'
    replace_string = 'Egor2000'
    
    print("=" * 70)
    print("Testing Binary String Replacement")
    print("=" * 70)
    
    # Create test file with the search string
    print("\n1. Creating test binary file with 'система' string...")
    
    # Create a simple binary file with some data and the search string
    test_data = bytearray(b'\x7fELF' + b'\x00' * 100)  # Fake ELF header
    
    # Add the string in UTF-8 encoding (padded to same length as replacement)
    search_bytes_utf8 = search_string.encode('utf-8')  # 14 bytes
    replace_bytes = replace_string.encode('utf-8')  # 8 bytes
    
    # Pad replace string to match search length
    if len(replace_bytes) < len(search_bytes_utf8):
        replace_bytes_padded = replace_bytes + b'\x00' * (len(search_bytes_utf8) - len(replace_bytes))
    else:
        replace_bytes_padded = replace_bytes[:len(search_bytes_utf8)]
    
    # Insert the search string multiple times
    test_data.extend(b'\x00' * 50)
    test_data.extend(b'Test: ')
    test_data.extend(search_bytes_utf8)
    test_data.extend(b' End\x00')
    test_data.extend(b'\x00' * 100)
    test_data.extend(b'Second: ')
    test_data.extend(search_bytes_utf8)
    test_data.extend(b' Done\x00')
    test_data.extend(b'\x00' * 50)
    
    original_size = len(test_data)
    
    with open(test_file, 'wb') as f:
        f.write(test_data)
    
    print(f"   Created: {test_file} ({len(test_data)} bytes)")
    print(f"   Search string (UTF-8): {search_bytes_utf8.hex()} ({len(search_bytes_utf8)} bytes)")
    print(f"   Replace string (padded): {replace_bytes_padded.hex()} ({len(replace_bytes_padded)} bytes)")
    
    # Find occurrences
    print("\n2. Searching for occurrences...")
    positions = []
    offset = 0
    while True:
        pos = test_data.find(search_bytes_utf8, offset)
        if pos == -1:
            break
        positions.append(pos)
        print(f"   Found at offset: {pos} (0x{pos:x})")
        offset = pos + 1
    
    print(f"\n   Total occurrences found: {len(positions)}")
    
    # Perform replacement
    print("\n3. Performing replacement...")
    with open(test_file, 'rb') as f:
        data = bytearray(f.read())
    
    replacements = 0
    for pos in reversed(positions):
        data[pos:pos + len(search_bytes_utf8)] = replace_bytes_padded
        replacements += 1
    
    # Verify size
    if len(data) != original_size:
        print(f"   ❌ ERROR: Size changed! Original: {original_size}, New: {len(data)}")
        return False
    
    print(f"   ✓ Replaced {replacements} occurrence(s)")
    print(f"   ✓ File size maintained: {len(data)} bytes")
    
    # Write back
    with open(test_file, 'wb') as f:
        f.write(data)
    
    # Verify replacement
    print("\n4. Verifying replacement...")
    with open(test_file, 'rb') as f:
        verify_data = f.read()
    
    if search_bytes_utf8 in verify_data:
        print("   ❌ ERROR: Search string still found in file!")
        return False
    
    if replace_bytes in verify_data:
        print(f"   ✓ Replacement string found in file")
    
    count_replace = verify_data.count(replace_bytes)
    print(f"   ✓ Found {count_replace} occurrence(s) of replacement string")
    
    # Show context around replacements
    print("\n5. Showing context around replacements:")
    offset = 0
    for i in range(count_replace):
        pos = verify_data.find(replace_bytes, offset)
        if pos >= 0:
            start = max(0, pos - 10)
            end = min(len(verify_data), pos + len(replace_bytes) + 10)
            context = verify_data[start:end]
            
            # Try to decode as ASCII for display
            context_str = ''
            for b in context:
                if 32 <= b < 127:
                    context_str += chr(b)
                else:
                    context_str += f'[{b:02x}]'
            
            print(f"   Occurrence {i+1} at offset {pos}: ...{context_str}...")
            offset = pos + 1
    
    print("\n" + "=" * 70)
    print("✓ Test completed successfully!")
    print("=" * 70)
    
    # Cleanup
    print(f"\nCleaning up test file: {test_file}")
    os.remove(test_file)
    
    return True


def main():
    try:
        success = test_replacement()
        return 0 if success else 1
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
