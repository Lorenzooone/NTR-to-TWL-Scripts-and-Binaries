# NTR to TWL Scripts and Binaries

A collection of scripts and binaries that can be used to turn a NTR game into a TWL game that can be booted as a cartridge from the regular DSi Menu launcher.

The user can add TWL features as needed, after the initial setup is done by the binaries.

This was tested using "Italian Pokémon Platinum", "European Mario Kart DS", "USA DSi WiFi Pokémon Platinum (by Mikelan98 and Adastra)" and "European Pokémon Mystery Dungeon: Explorers of Sky". It works properly when booted from the regular DSi Menu Launcher.
Also works when using MelonDS and No$GBA, although compatibility with emulators is more of an happy accident, considering the real hardware is way more strict (and annoying to debug) when it comes to timing requirements and cache/PU region conflicts.

This setup works on pre-compiled retail ROMs by doing minimal changes. When re-compiling ROMs or doing heavy changes to the games, it should be possible to include the included setup code directly without needing to use this setup (MIT License).

[Example of the setup working for "USA DSi WiFi Pokémon Platinum (by Mikelan98 and Adastra)"](https://www.youtube.com/shorts/tK8TgeoQNdc)

## Scripts

The scripts are divided into a \*\_initial\_setup\*.sh script and a \*_post\_manual\_setup\*.sh script.
In the middle, they require an user to manually find and change a couple of addresses to ensure the code is called, and that it works properly (which involves mainly avoiding PU region issues).

Alternatively, the user may decide to alter the source NTR ROMs instead, and just call the two scripts consecutively (though that may end up creating confusion if making patches).

The scripts are found inside the game-specific folders (mkds\_eu, pokemon\_pla\_ita, pokemon\_pla\_usa\_dsi\_wifi and pmd\_eos\_eu), in a non-dev and a dev version, and make use of the following non-included tools that the user should download/compile: [DSRomEncryptor](https://github.com/Gericom/DSRomEncryptor), [ortin](https://github.com/Lorenzooone/ortin), [ndstool](https://github.com/blocksds/ndstool) and [ntool](https://github.com/smiRaphi/ntool) (this last one being optional, as it is only needed when making dev builds).

The files manual\_edits\_*.txt included in the game-specific folders are included as examples that explain the small manual changes to the game ROM needed for the setup to work.

## Binaries

The binaries included are very small and simple hand-written PIC assembly. In the included examples, their code is called by abusing TWL binary loading (on Nintendo DSi/3DS) and memory mirrors (on regular Nintendo DS).

The folder generic\_example\_binaries contains the most generic version of the binaries (initially built for Italian Pokémon Platinum). These are then specialized as needed in the game-specific folders (mkds\_eu, pokemon\_pla\_ita, pokemon\_pla\_usa\_dsi\_wifi and pmd\_eos\_eu).

The binaries were created by hand while using No$GBA during testing, hence the binaries themselves are the source. Not ideal, but should be easy-ish to convert to a .asm file if needed.

### ARM7i

The included ARM7i binary does the following:
- Initializes REG\_GPIO\_WIFI to a sane default
- Initializes the "Return to Menu" I2C PM
- Waits for ARM9i to report that the header was properly set up where the software expects it (comms offset specified at 0x8 in the binary, comms value specified at 0xC in the binary)
- Sets the BIOS to NTR mode (optional, may be removed based on user needs)
- Initializes WiFi I2C PM and SCFG_WL, enough for the retail launcher to use TWL/NTR WiFi properly
- Replaces the provided call to SWI 0x1B with the one in the binary (optional, by default off, fixes sound issues when the BIOS is set to TWL mode, the 0xEEEEEEEE at 0x4 in the binary must be replaced with the address that needs to be changed for this to work!!!)

### ARM9i

The included ARM9i binary does the following:
- Sets up the header where NTR binaries expect it (0x27FFE00), if it detects being on a TWL and it doesn't find the header
- Sets up boot information (chip ID and identifiers) where NTR binaries expect them (0x27FFC00/0x27FF800), if it detects it is missing
- Reports to ARM7i that the header was properly set up where the software expects it (comms offset specified at 0x8 in the binary, comms value specified at 0xC in the binary)
- Flushes the cache
