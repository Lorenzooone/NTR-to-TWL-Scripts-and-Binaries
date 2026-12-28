#!/bin/sh

TWL_FILE=pokemon_pla_usa_dsi_wifi.dsi

NDSTOOL_PATH=/opt/blocksds/core/tools/ndstool/ndstool
PYTHON3_COMMAND=python3
NTOOL_PATH=ntool/ntool.py # Only used for dev builds

${NDSTOOL_PATH} -fh ${TWL_FILE}
#${PYTHON3_COMMAND} ${NTOOL_PATH} srl_retail2dev ${TWL_FILE}
