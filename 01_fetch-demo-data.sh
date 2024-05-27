#!/usr/bin/env bash
#
# SPDX-License-Identifier: AGPL-3.0-only OR LicenseRef-Univention-Proprietary
# SPDX-FileCopyrightText: 2024 Univention GmbH
#
# Download demo data from UCS.
#

# Directory to store the demo data in.
OUTPUT_DIR=data

# Go to: https://git.knut.univention.de/univention/ucs/-/tree/5.2-0/test/univention-demo-configuration/data
# In the top right, click on "Code" -> Under "Download this directory" copy the link to the "tar.bz2" file.
DEMO_DATA_URL="https://git.knut.univention.de/univention/ucs/-/archive/5.2-0/ucs-5.2-0.tar.bz2?path=test/univention-demo-configuration/data"

# Create output directory if it does not exist yet
[ ! -d ${OUTPUT_DIR}/ ] && mkdir ${OUTPUT_DIR}/

# Check that output directory is empty
if [ ! -z "$(ls -A ${OUTPUT_DIR})" ]; then
    echo "Output directory is not empty: ${OUTPUT_DIR}"
    echo "Delete the directory before running this script."
    exit 1
fi

# Use temporary file for downloading the Git data
TEMP_FILE=$(mktemp)
# Use temporary directory for extracting the Git data
TEMP_DIR=$(mktemp --directory)

echo "Downloading demo data..."
curl --output "${TEMP_FILE}" ${DEMO_DATA_URL}

echo "Extracting archive..."
tar --extract \
    --bzip2 \
    --file="${TEMP_FILE}" \
    --directory="${TEMP_DIR}" \
    --include="**/data.csv" \
    --include="**/images"

echo "Moving files to ${OUTPUT_DIR} ..."
find "${TEMP_DIR}" -type f -name data.csv -exec mv "{}" "${OUTPUT_DIR}" \; -quit || exit 1
find "${TEMP_DIR}" -type d -name images -exec mv "{}" "${OUTPUT_DIR}" \; -quit || exit 1

echo "Cleaning up..."
rm "${TEMP_FILE}"
rm -r "${TEMP_DIR}"

# There is a slightly shorter version of this, which is also slightly unsafe
# as it does not check the contents of the downloaded file:
#
# curl ${DEMO_DATA_URL} \
#   | tar --extract --bzip2 --file=- --strip-components=4 --include="**/data.csv" --include="**/images" --directory ${OUTPUT_DIR}
