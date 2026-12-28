#!/bin/sh

NTR_FILE=pmd_eos_eu.nds
TWL_FILE=pmd_eos_eu.dsi

ARM7I_FILE=pmd_eos_eu/code_arm7i_pmd_eos_eu_dsi_bios.bin
#ARM7I_FILE=generic_example_binaries/code_arm7i.bin
ARM9I_FILE=generic_example_binaries/code_arm9i.bin

NDSTOOL_PATH=/opt/blocksds/core/tools/ndstool/ndstool
PYTHON3_COMMAND=python3
DOTNET_COMMAND=dotnet
DSROMENCRYPTOR_DLL_PATH=DSRomEncryptor/DSRomEncryptor.dll
ORTIN_PATH=ortin/build/bin/ortin

${PYTHON3_COMMAND} to_twl_header.py ${NTR_FILE} -o ${TWL_FILE} -a7i ${ARM7I_FILE} -a9i ${ARM9I_FILE} -a7irp 0x2B80000 -a9irp 0x2800A00
${NDSTOOL_PATH} -fh ${TWL_FILE}
${DOTNET_COMMAND} ${DSROMENCRYPTOR_DLL_PATH} --dsidev ${TWL_FILE} ${TWL_FILE}
#${DOTNET_COMMAND} ${DSROMENCRYPTOR_DLL_PATH} ${TWL_FILE} ${TWL_FILE} # Without this the cartridge isn't recognized...
${ORTIN_PATH} enc_nds ${TWL_FILE} ${TWL_FILE} # Important, else the header SHA1-HMAC stuff isn't properly calculcated...
${NDSTOOL_PATH} -fh ${TWL_FILE}
