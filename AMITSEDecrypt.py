#!/usr/bin/env python3
"""
ASUS UEFI/BIOS Password Recovery Tool
Author: Anubhav Gain (anubhavg@infopercept.com)
GitHub: @anubhavg-icpl

Extracts and decrypts AMI firmware images to recover supervisor passwords
stored in the AMITSESetup NVRAM variable.
"""

import sys
import os
import platform
from pathlib import Path

if len(sys.argv) < 2:
    print("Usage: python3 AMITSEDecrypt.py <PATH/TO/BIOS.rom>")
    print("\nExample: python3 AMITSEDecrypt.py backup.rom")
    sys.exit(1)

def decode(pw_hash):
    """
    Decode AMI BIOS password hash using XOR decryption.
    
    Args:
        pw_hash: Integer representation of the password hash
        
    Returns:
        Decrypted password string
    """
    AMI_XOR_KEY = 0x5B93B62611BA6C4DC7E022747D07D89A332E8EC1E95444E89F7BFA0E55A2B0350BC9665CC1EF1C83
    dec = pw_hash ^ AMI_XOR_KEY
    res = hex(dec)[2:]
    fin = ""

    for i, char in enumerate(res):
        if i % 4 < 2:
            fin += char
    
    return bytes.fromhex(fin).decode(errors="ignore")

def extract(imagePath):
    """
    Extract UEFI firmware image using UEFIExtract tool.
    
    Args:
        imagePath: Path to the firmware image file
        
    Returns:
        Path to the extracted dump directory
    """
    basePath = Path(__file__).parent.resolve()

    if platform.system() == "Linux":
        toolPath = Path(basePath, "UEFIExtract")
        os.system(f'"{toolPath}" "{imagePath}" > /dev/null 2>&1')
    elif platform.system() == "Windows":
        toolPath = Path(basePath, "UEFIExtract.exe")
        os.system(f'"{toolPath}" "{imagePath}" > nul 2>&1')
    else:
        raise Exception(f"Unsupported platform: {platform.system()}")

    return Path(imagePath.parent, str(imagePath.name) + ".dump")

def search(dumpPath):
    """
    Search for AMITSESetup NVRAM variables in the extracted dump.
    
    Args:
        dumpPath: Path to the extracted firmware dump directory
        
    Returns:
        List of paths to AMITSESetup directories
    """
    return list(dumpPath.rglob("*AMITSESetup"))


def main():
    """Main execution function."""
    imagePath = Path(sys.argv[1])
    
    if not imagePath.exists():
        print(f"Error: File not found: {imagePath}")
        sys.exit(1)
    
    print(f"[*] Extracting {imagePath}\n")
    dumpPath = extract(imagePath)
    
    if not dumpPath.exists():
        print(f"Error: Extraction failed. Dump directory not created.")
        sys.exit(1)
    
    print(f"[*] Searching {dumpPath}\n")
    results = search(dumpPath)
    
    if not results:
        print("[-] No AMITSESetup NVRAM variables found.")
        print("    This may not be an AMI BIOS image, or no password is set.")
        sys.exit(1)
    
    passwords_found = False
    
    for result in results:
        filePath = Path(result, "body.bin")
        
        if not filePath.exists():
            continue
        
        with open(filePath, mode='rb') as file:
            fileContent = file.read()
        
        HASH_SIZE = 40
        offset = 0
        
        while (offset + HASH_SIZE) <= len(fileContent):
            pw_hash = int(fileContent[offset:offset+HASH_SIZE].hex(), base=16)
            
            if pw_hash != 0:
                passwords_found = True
                password = decode(pw_hash)
                
                password_type = "User" if offset == 0 else "Administrator" if offset == HASH_SIZE else "Unknown"
                
                print(f"[+] Found {password_type} password hash")
                print(f"    File: {filePath}")
                print(f"    Offset: {hex(offset)}")
                print(f"    Decoded Password: {password}\n")
            
            offset += HASH_SIZE
    
    if not passwords_found:
        print("[-] No password hashes found in AMITSESetup variables.")
        print("    The BIOS may not have a password set.")
    else:
        print("[*] Password recovery complete!")


if __name__ == "__main__":
    main()