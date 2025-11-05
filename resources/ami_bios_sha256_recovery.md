# Recovering BIOS Password from AMI UEFI (SHA-256 Hash Method)

**Original Research by:** Hyedryn  
**Documented by:** Anubhav Gain  
**Source:** https://gist.github.com/Hyedryn/f98b6bb40d17fea880ab03f0941850e8

## Overview

This guide provides a step-by-step process to recover BIOS passwords from modern AMI UEFI systems (such as Asus VivoBook) where passwords are stored as SHA-256 hashes rather than XOR-encoded values.

## Prerequisites

- **Memory Dump Tools**: 
  - Software method: Flash Programming Tool from CSME System Tools kit
  - Hardware method: SPI programmer (e.g., CH341A)
- **Hashcat**: Password cracking tool
  - Download: https://hashcat.net/hashcat/
- **UEFITool**: For analyzing BIOS dumps
  - Download: https://github.com/LongSoft/UEFITool/releases

## Step 1: Obtaining the Memory Dump

### Software Method (Recommended)
1. Download CSME System Tools kit for your hardware
2. Use Flash Programming Tool to dump BIOS
3. Identify the correct version for your specific hardware

### Hardware Method
1. Use an SPI programmer (e.g., CH341A with clip)
2. Connect to the BIOS chip
3. Dump the flash contents

## Step 2: Identifying the Password Format

Open the dump in UEFITool and locate the AMITSESetup variable. The encrypted password format indicates the encryption method:

- **64 HEX digits**: SHA-256 hash (null-padded) - **Use this guide**
- **40 HEX digits**: SHA-1 hash (null-padded)
- **Other lengths**: XOR-encoded (see XOR recovery guide)

## Step 3: Understanding SHA-256 Password Storage

### Forward Problem: Password to Hash

#### Example: Converting "password" to stored hash

1. **Convert to HEX** (UTF-16LE format):
   ```
   Original: password
   HEX: 700061007300730077006F0072006400
   ```

2. **Pad to Maximum Length** (20 characters = 80 hex chars):
   ```
   Padded: 700061007300730077006F0072006400000000000000000000000000000000000000000000000000
   ```

3. **Hash with SHA-256**:
   ```
   SHA-256: a533a3987cb2994f3871dd3ca7ac57c15d21e1607d32ba224994ec8d349087a4
   ```

### Key Insight

The password is:
1. Encoded in UTF-16LE (2 bytes per character)
2. Padded with null bytes (0000) to maximum password length
3. Hashed with SHA-256

This means Hashcat needs to try all combinations with appropriate padding (salt).

## Step 4: Brute-Force with Hashcat

### The Hashcat Script

Save this as `crack_bios.sh`:

```bash
#!/bin/bash

# Add your SHA-256 hash here
hashes=(
    "a533a3987cb2994f3871dd3ca7ac57c15d21e1607d32ba224994ec8d349087a4"  # Example
)

# Generate hash files with padding as salt
for i in {4..64..4}; do
    num=$((20 - i / 4))
    file="hashes_admin_c${num}.txt"
    for hash_value in "${hashes[@]}"; do
        zeros=$(printf '0%.0s' $(seq 1 $i))
        echo "${hash_value}:${zeros}" >> "${file}"
    done
done

# Define character sets to try
charsets=(
    "?d"          # Digits only
    "?d?l?u"      # Digits + lowercase + uppercase
    "?d?l?u?s"    # Digits + lowercase + uppercase + special chars
)

# Try all password lengths from 4 to 19 characters
for length in $(seq 4 19); do
    for charset in "${charsets[@]}"; do
        echo "Running hashcat for length ${length} with charset ${charset}"
        hashcat -m 1430 -a 3 -O -1 "$charset" --hex-salt \
                "hashes_admin_c${length}.txt" \
                --increment-min="${length}" \
                --increment-max="${length}" \
                -i "?1?1?1?1?1?1?1?1?1?1?1?1?1?1?1?1?1?1?1?1"
    done
done
```

### Understanding the Script

- **Mode 1430**: SHA-256 with hex salt
- **Attack mode 3**: Brute-force
- **-O flag**: Optimized kernels (faster but limited password length)
- **--hex-salt**: Treats salt (padding) as hex
- **Salt length**: Varies to maintain constant total length (80 hex chars)

### Character Set Options

```bash
?d         # 0-9 (fastest)
?l         # a-z
?u         # A-Z
?s         # Special characters (!@#$%^&* etc.)
?d?l?u     # Alphanumeric (good balance)
?d?l?u?s   # All printable (slowest but complete)
```

## Step 5: Running the Attack

1. **Edit the script** with your hash:
   ```bash
   nano crack_bios.sh
   # Replace the hash in the hashes=() array
   ```

2. **Make executable**:
   ```bash
   chmod +x crack_bios.sh
   ```

3. **Run the script**:
   ```bash
   ./crack_bios.sh
   ```

4. **Monitor progress**: Hashcat will show speed and estimated time

5. **Check results**:
   ```bash
   cat hashcat.potfile
   ```

## Step 6: Understanding Results

### Example Output
```
9cfa188567408e1134ede6aa5396e411e86ba5d02cca6de4123ea0e3df5e4055:00000000000000000000000000000000000000000000000000000000:SKD123
```

**Format:** `hash:salt:password`

The password is: **SKD123**

## Performance Expectations

| Password Length | Charset      | Approximate Time |
|----------------|--------------|------------------|
| 4-6 chars      | ?d?l?u       | Minutes          |
| 7-8 chars      | ?d?l?u       | Hours            |
| 9-10 chars     | ?d?l?u       | Days             |
| 11+ chars      | ?d?l?u       | Weeks+           |

*Times vary based on GPU performance*

## Important Notes

### QWERTY Layout
If your keyboard is AZERTY, QWERTZ, etc., the password is still stored in QWERTY format.

**Example:**
- You typed: `AAAA` (on AZERTY keyboard)
- Stored as: `QQQQ` (QWERTY equivalent)

### Optimizing the Attack

1. **Start with common patterns**:
   - Dictionary words
   - Keyboard patterns (qwerty, 12345, etc.)
   - Default passwords

2. **Reduce character set** if you know:
   - Password contains only numbers: Use `?d`
   - No special chars: Use `?d?l?u`

3. **Use GPU acceleration**:
   - Multiple GPUs can speed up significantly
   - Check GPU compatibility with Hashcat

## Verified Working On

- ✅ Asus VivoBook X412D
- ✅ Asus TUF DASH F15 (FX516PE)
- ✅ Various Asus models with AMI UEFI

## Alternative: Password Removal

If cracking takes too long, you can:

1. Null out the hash in the BIOS dump
2. Flash the modified dump back using SPI programmer
3. BIOS will boot without password

**Warning**: This requires hardware flashing and risks bricking the device if done incorrectly.

## Troubleshooting

### Hash Not Found
- Verify you have the correct AMITSESetup entry
- Check for multiple entries (use newest one)
- Ensure hash is exactly 64 hex characters

### Hashcat Errors
- Update to latest Hashcat version
- Update GPU drivers
- Try without `-O` flag if password is long

### Script Not Working
- Check bash syntax (run with `bash -x crack_bios.sh`)
- Verify Hashcat is in PATH
- Ensure sufficient disk space for hash files

## Credits

Original research and methodology by **Hyedryn**  
Compiled and formatted by **Anubhav Gain**

## Related Resources

- [AMI BIOS XOR Recovery Guide](./AMI_BIOS_XOR_Recovery.md)
- [Hashcat Documentation](https://hashcat.net/wiki/)
- [UEFITool GitHub](https://github.com/LongSoft/UEFITool)
