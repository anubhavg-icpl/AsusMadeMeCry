# Recovering BIOS Password from AMI Aptio UEFI (XOR Method)

**Original Research by:** en4rab  
**Documented by:** Anubhav Gain  
**Source:** https://gist.github.com/en4rab/550880c099b5194fbbf3039e3c8ab6fd

## Overview

This document describes the process of recovering BIOS passwords from AMI Aptio UEFI systems (such as Panasonic CF-U1 mk2) where passwords are obfuscated using XOR encryption rather than hashed.

## Prerequisites

- **AFUWINGUI.EXE** (AMI Firmware Update Utility) version 3.09.03.1462 or similar
  - Available at: https://www.ami.com/support-other/
  - Click on "Aptio 4 AMI Firmware Update Utility"
- **UEFITool_NE** (New Engine version)
  - Available at: https://github.com/LongSoft/UEFITool/releases
  - The NE version handles AMI's NVRAM format better

## Step 1: Dumping the BIOS Flash

1. Run `AFUWINGUI.EXE`
2. Navigate to the "Information" tab
3. Click the "Save" button at the bottom to backup your BIOS
4. Default filename will be `afuwin.rom`

## Step 2: Locating the Password Data

1. Open the saved ROM file with UEFITool_NE
2. Expand: `EfiFirmwareFilesystemGuid >> NVRAM`
3. Look for the GUID: `C811FA38-42C8-4579-A9BB-60E94EDDFB34` (AMITSESetup)
4. Find the entry with subtype "Data" (not "Link")
   - If you find a "Link" entry, right-click and select "Go to data"
5. Right-click on the Data entry and select "Body hex view"

## Step 3: Understanding the Data Structure

The hex view will show something like:

```
0000  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00  ................
0010  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00  ................
0020  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00  ................
0030  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00  ................
0040  7B 13 94 A6 07 3A 29 CD D2 60 1A F4 5C 87 ED 1A  {."¦.:)ÍÒ`.ô\‡í.
0050  07 AE AE 41 DC D4 0A 68 AB FB FA 0E 55 A2 B0 35  .®®AÜÔ.h«ûú.U¢°5
0060  0B C9 66 5C C1 EF 1C 83 77 16 D2 A9 2D 3D 88 D0  .Éf\Áï.ƒw.Ò©-=ˆÐ
0070  E3 63 3E F7 99 8A F4 1D 4F B1 AA 44 05 D8 60 6B  ãc>÷™Šô.O±ªD.Ø`k
0080  01
```

**Data Structure:**
- `0x00-0x3F`: User password (currently unset in example)
- `0x40-0x7F`: Obfuscated administrator password
- `0x80`: Quiet boot flag

## Step 4: The XOR Encryption

AMI uses a simple XOR encryption with a rotating key:

```c
VOID PasswordEncode(CHAR16 *Password, UINTN MaxSize)
{
    UINTN ii;
    unsigned int key = 0x935b;

    // Encode the password
    for (ii = 1; ii <= MaxSize/2; ii++)
        Password[ii-1] = (CHAR16)(Password[ii-1] ^ (key*ii));
}
```

## Step 5: Decoding the Password

### Example: Decoding "adm1nistrat0r"

**Encrypted bytes:**
```
7B 13 94 A6 07 3A 29 CD D2 60 1A F4 5C 87 ED 1A
07 AE AE 41 DC D4 0A 68 AB FB FA 0E 55 A2 B0 35
0B C9 66 5C C1 EF 1C 83 77 16 D2 A9 2D 3D 88 D0
E3 63 3E F7 99 8A F4 1D 4F B1 AA 44 05 D8 60 6B
```

**XOR with key pattern:**
```
5B 93 B6 26 11 BA 6C 4D C7 E0 22 74 7D 07 D8 9A
33 2E 8E C1 E9 54 44 E8 9F 7B FA 0E 55 A2 B0 35
0B C9 66 5C C1 EF 1C 83 77 16 D2 A9 2D 3D 88 D0
E3 63 3E F7 99 8A F4 1D 4F B1 AA 44 05 D8 60 6B
```

**Result (ignoring 0x80 bytes):**
```
20 22 16 45 15 38 21 35 34 20 35 4E 34
```

## Step 6: Scancode to ASCII Mapping

The decoded values are UEFI scancodes. Use this table to convert:

| Hex | Char | EFIKey    | Hex | Char | EFIKey     |
|-----|------|-----------|-----|------|------------|
| 10  | z    | EfiKeyB1  | 30  | Tab  | EfiKeyTab  |
| 14  | b    | EfiKeyB5  | 34  | r    | EfiKeyD4   |
| 15  | n    | EfiKeyB6  | 35  | t    | EfiKeyD5   |
| 16  | m    | EfiKeyB7  | 38  | i    | EfiKeyD8   |
| 20  | a    | EfiKeyC1  | 39  | o    | EfiKeyD9   |
| 21  | s    | EfiKeyC2  | 44  | `    | EfiKeyE0   |
| 22  | d    | EfiKeyC3  | 45  | 1    | EfiKeyE1   |
| 34  | r    | EfiKeyD4  | 4E  | 0    | EfiKeyE10  |

**Example decode:**
```
20 22 16 45 15 38 21 35 34 20 35 4E 34
a  d  m  1  n  i  s  t  r  a  t  0  r
```

Result: **adm1nistrat0r**

## Tools

You can use the included `AMITSEDecrypt.py` script to automate this process:

```bash
python AMITSEDecrypt.py afuwin.rom
```

## Important Notes

1. **Data vs Link entries**: Always work with "Data" entries, not "Link" entries
2. **Multiple AMITSESetup entries**: When passwords are changed, new entries are created
3. **0x80 bytes**: These may encode modifier keys (Shift, Alt, etc.) but can be ignored for basic decoding
4. **QWERTY layout**: Passwords are stored in QWERTY format regardless of keyboard layout

## Applicability

This method works for:
- AMI Aptio UEFI BIOS systems using XOR encryption
- Panasonic CF-U1 and similar models
- Any AMI BIOS where password data is XOR-encoded (not hashed)

## When This Method Won't Work

If you see:
- 64 hex digits: Likely SHA-256 hash (see SHA-256 recovery guide)
- 40 hex digits: Likely SHA-1 hash
- All zeros in AMITSESetup: Password may be stored elsewhere or hashed

## Credits

Original research and documentation by **en4rab**  
Compiled and formatted by **Anubhav Gain**
