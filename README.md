# ASUS UEFI/BIOS Password Recovery Tool

A professional tool to recover lost or forgotten UEFI/BIOS passwords on newer ASUS TUF laptops with no CMOS/hard reset options.

## Author

**Anubhav Gain**  
- GitHub: [@anubhavg-icpl](https://github.com/anubhavg-icpl)
- Email: anubhavg@infopercept.com

## Overview

This tool extracts and decrypts AMI firmware images to recover supervisor passwords stored in the AMITSESetup NVRAM variable. It works on newer ASUS TUF laptops (tested on FX517ZM) where traditional CMOS battery removal or hardware reset methods are not available.

## Features

- Automatic firmware extraction using UEFIExtract
- Password hash detection and decryption
- Cross-platform support (Windows/Linux)
- No hardware modifications required
- Works while OS is accessible

## Requirements

- Python 3.6 or higher
- UEFIExtract (included)
- Administrator/Root privileges
- Access to Windows OS on the target machine

## Installation

```bash
git clone https://github.com/anubhavg-icpl/asus-bios-password-recovery.git
cd asus-bios-password-recovery
```

No additional dependencies required - the tool uses Python standard library only.

## Usage

### Step 1: Create BIOS Backup

**On Windows:**

1. Download AMI Firmware Update Utility from: https://www.ami.com/bios-uefi-utilities/
2. Extract the "Aptio V AMI Firmware Update Utility"
3. Navigate to: `afu/afuwin/64/AfuWin64/AfuWin64/`
4. Open Command Prompt as Administrator
5. Run the backup command:

```cmd
cd C:\path\to\AfuWin64
afuwinx64.exe backup.rom /O
```

This creates a `backup.rom` file containing your BIOS dump.

### Step 2: Decrypt Password

Transfer the `backup.rom` file to the tool directory and run:

```bash
python3 AMITSEDecrypt.py backup.rom
```

The tool will:
1. Extract the firmware image
2. Search for AMITSESetup NVRAM variables
3. Locate password hashes
4. Decrypt and display passwords

### Example Output

```
Extracting backup.rom

Searching backup.rom.dump

Found possible password hash in backup.rom.dump/NVRAM/AMITSESetup/body.bin at offset 0x0
Decoded Password: YourPassword123

Found possible password hash in backup.rom.dump/NVRAM/AMITSESetup/body.bin at offset 0x28
Decoded Password: AdminPass456
```

## Supported Devices

Tested and working on:
- ASUS TUF FX517ZM
- ASUS Zenbook (2023 models)
- Other newer ASUS laptops with AMI BIOS

**Note:** This method only works if you can still access your operating system.

## How It Works

1. **Firmware Extraction**: Uses UEFIExtract to parse the BIOS image structure
2. **NVRAM Search**: Locates AMITSESetup variables containing password hashes
3. **Hash Decryption**: Applies AMI's password encoding algorithm in reverse
4. **Password Recovery**: Extracts both User and Administrator level passwords

The decryption algorithm XORs the stored hash with a known AMI constant:
```
0x5B93B62611BA6C4DC7E022747D07D89A332E8EC1E95444E89F7BFA0E55A2B0350BC9665CC1EF1C83
```

## Security Notice

⚠️ **Important Security Information:**

- This tool is intended for legitimate password recovery on devices you own
- Always backup your BIOS before any modifications
- Keep recovered passwords secure
- This demonstrates why BIOS passwords alone are not sufficient security
- Physical security remains critical for sensitive devices

## Troubleshooting

### No Password Hashes Found
- Ensure the backup was created correctly with `/O` flag
- Verify you have a BIOS password actually set
- Try creating a fresh backup

### UEFIExtract Not Working
- Ensure the correct binary is executable: `chmod +x UEFIExtract` (Linux)
- Check Windows Defender isn't blocking UEFIExtract.exe

### Decoded Password Contains Garbage Characters
- The hash may be from a different offset - check other results
- Password may use special characters - try each decoded result

## Technical Details

### File Structure
```
AMITSESetup NVRAM Variable:
- Offset 0x00-0x27: User Password Hash (40 bytes)
- Offset 0x28-0x4F: Administrator Password Hash (40 bytes)
```

### Encoding Scheme
AMI uses a custom XOR-based encoding with byte reordering. The tool reverses this process to extract plaintext passwords.

## Credits

Based on research and documentation from:
- Original method by Pasta_Tsunami (Reddit r/ASUS)
- AMITSESetup decryption research from BadCaps forum
- ASUS ROG Forum community contributions

## License

MIT License - See LICENSE file for details

## Disclaimer

This tool is provided for educational and legitimate recovery purposes only. Users are responsible for ensuring they have proper authorization to access any systems they use this tool on. The author assumes no liability for misuse.

## Contributing

Contributions welcome! Please submit issues and pull requests on GitHub.

---

**Made with determination by Anubhav Gain**  
*Because sometimes manufacturers make us cry, but we find solutions anyway.*
