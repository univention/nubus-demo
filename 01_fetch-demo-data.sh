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
DEMO_DATA_URL="https://git.knut.univention.de/univention/dev/ucs/-/archive/5.2-0/ucs-5.2-0.tar.bz2?path=test/univention-demo-configuration/data"

# Create output directory if it doesn't exist
[ ! -d "${OUTPUT_DIR}" ] && mkdir "${OUTPUT_DIR}"

# Check if output directory is empty
if [ ! -z "$(ls -A ${OUTPUT_DIR})" ]; then
    echo "Output directory is not empty: ${OUTPUT_DIR}"
    echo "Delete the directory before running this script."
    exit 1
fi

# Use temporary directory for extracting the Git data
TEMP_FILE=$(mktemp)
TEMP_DIR=$(mktemp -d)

echo "Downloading demo data..."
curl --output "${TEMP_FILE}" "${DEMO_DATA_URL}"

# extract downloaded archive into temp directory
echo "Extracting archive..."
tar -xjf "${TEMP_FILE}" -C "${TEMP_DIR}"

echo "Moving files to ${OUTPUT_DIR} ..."

# find and move data.csv to output dir
find "${TEMP_DIR}" -name "data.csv" -exec mv {} "${OUTPUT_DIR}/" \;

# find and move images to output dir
find "${TEMP_DIR}" -name "images" -exec cp -r {} "${OUTPUT_DIR}/" \;

# remove temp stuff
echo "Cleaning up..."
rm "${TEMP_FILE}"
rm -rf "${TEMP_DIR}"

# There is a slightly shorter version of this, which is also slightly unsafe
# as it does not check the contents of the downloaded file:
#
# curl ${DEMO_DATA_URL} \
#   | tar --extract --bzip2 --file=- --strip-components=4 --include="**/data.csv" --include="**/images" --directory ${OUTPUT_DIR}

# Print completion message
echo "Demo data successfully downloaded and extracted to ${OUTPUT_DIR}."
