#!/usr/bin/env python3
#
# SPDX-License-Identifier: AGPL-3.0-only OR LicenseRef-Univention-Proprietary
# SPDX-FileCopyrightText: 2024 Univention GmbH

"""Import example user data including profile images to Nubus."""

import argparse
import base64
import csv
import logging
import os.path

from univention.admin.rest.client import UDM, UnprocessableEntity


# Field names in the CSV file
FIELDS = (
    "dn uid firstname lastname displayName gender birthplace birthday age imageref "  # 0-9
    "mail office organisation department employeeType degree manager managerDN "  # 10-17
    "ip18 num19 ip20 num21 home22 phone roomNumber num25 str26 uid27 employeeNumber computerType"  # 18-30
).split()

# Default password for users
USER_PASSWORD="univention"


class Importer:
    def __init__(self, udm: UDM):
        self._log = logging.getLogger("Importer")
        self._log.setLevel(logging.DEBUG)

        self._udm = udm

        # determine LDAP base DN
        self.base_dn = self._udm.get_ldap_base()

        # determine mail domain
        mod = self._udm.get("mail/domain")
        shallow_obj = next(mod.search())
        obj = shallow_obj.open()
        self.mail_domain = obj.properties["name"]

        self._log.info("UDM-REST-API available!")
        self._log.info(f"LDAP base DN: {self.base_dn}")
        self._log.info(f"Email domain: {self.mail_domain}")

    def create_udm_object(self, module: str, position: str, properties: dict, existing="update") -> None:
        mod = self._udm.get(module)
        self._log.info(f"Creating {module} at {position}")
        if position:
            obj = mod.new(position=position)
        else:
            obj = mod.new()
            position = obj.position
        obj.properties.update(properties)
        try:
            obj.save()
            self._log.info(f"Created {module} object at {position}")
        except UnprocessableEntity as exc:
            object_exists_message = '"dn" Object exists'
            # TODO: Find a more robust way to check if the object exists
            object_exists = object_exists_message in str(exc)

            if object_exists and (existing == "ignore"):
                self._log.info(f"Could not create {module} object at {position} ... already exists.")
            elif object_exists and (existing == "update"):
                # try to guess the DN of the existing object
                if module == "users/user":
                    dn = f"uid={obj.properties['username']},{position}"
                elif module == "groups/group":
                    dn = f"cn={obj.properties['name']},{position}"
                elif module == "container/ou":
                    dn = f"ou={obj.properties['name']},{position}"
                else:
                    raise Exception(f"Cannot update objects of type: {module}")

                self.update_udm_object(dn, properties)
            else:
                raise

    def update_udm_object(self, position, properties):
        obj = udm.obj_by_dn(position)
        obj.properties.update(properties)
        obj.save()
        self._log.info(f"Updated object at {position}")

    def append_to_list_property(self, position, name, entry):
        obj = udm.obj_by_dn(position)
        if entry not in obj.properties[name]:
            obj.properties[name].append(entry)
            obj.save()
            self._log.info(f"Appended to {name} at {position}: {entry}")
        else:
            self._log.info(f"Could not append {entry} to {name} at {position} ... already exists.")


def importRow(row: dict, image_dir: str, importer: Importer) -> None:
    ldap_base = importer.base_dn
    emailaddress = f"{row['uid']}@{importer.mail_domain}"
    img_path = os.path.join(image_dir, f"{row['firstname']}.{row['lastname']}.jpg".lower())
    try:
        with open(img_path, "rb") as fd:
            img_str = base64.b64encode(fd.read()).decode("ascii")
    except FileNotFoundError:
        img_str = None

    # OU container for user
    importer.create_udm_object(
        "container/ou",
        f"ou=People,{ldap_base}",
        dict(
            name=row["office"],
            userPath=True,
            groupPath=True,
        ),
        existing="update",
    )

    # create user
    importer.create_udm_object(
        "users/user",
        f"ou={row['office']},ou=People,{ldap_base}",
        dict(
            username=row["uid"],
            description="{displayName} - {employeeType} {department} {office}".format(**row),
            password=USER_PASSWORD,
            firstname=row["firstname"],
            lastname=row["lastname"],
            mailPrimaryAddress=emailaddress,
            organisation=row["organisation"],
            birthday=row["birthday"],
            jpegPhoto=img_str,
            employeeType=row["employeeType"],
            phone=[row["phone"]],
            roomNumber=[row["roomNumber"]],
            departmentNumber=[row["department"]],
            city=row["office"],
            employeeNumber=row["employeeNumber"],
            # need to override the password policies here
            overridePWHistory=True,
            overridePWLength=True,
            # openDesk / OX specific
            isOxUser=True,
            oxContext=1,
            oxAccess="opendesk_standard",
        ),
    )

    for row["GROUP"] in [
        f"users office {row['office']}",
        f"users department {row['department']}",
    ]:
        importer.create_udm_object(
            "groups/group",
            f"ou=People,{ldap_base}",
            dict(
                name=row["GROUP"],
            ),
            existing="update",
        )
        importer.append_to_list_property(
            f"cn={row['GROUP']},ou=People,{ldap_base}",
            "users",
            f"uid={row['uid']},ou={row['office']},ou=People,{ldap_base}",
        )


def main(filename: str, image_dir: str, udm: UDM) -> None:
    logging.basicConfig(level=logging.INFO)
    importer = Importer(udm)

    importer.create_udm_object(
        "container/ou",
        position=None,  # importer.base_dn,
        properties=dict(
            name="People",
            description="Employees of this company",
            groupPath=True,
        ),
        existing="update",
    )
    importer.create_udm_object(
        "container/ou",
        position=None,  # importer.base_dn,
        properties=dict(
            name="Departments",
            description="Resources of this company organized by department",
        ),
        existing="update",
    )

    with open(filename, "r") as fd:
        reader = csv.DictReader(fd, delimiter=",", quotechar='"', fieldnames=FIELDS)
        for row in reader:
            importRow(row, image_dir, importer)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-f", "--file", default="data/data.csv", help="CSV with user data")
    parser.add_argument("-i", "--images", default="data/images", help="Path to profile pictures")
    parser.add_argument("-u", "--user", required=True, help="UDM-REST-API username")
    parser.add_argument("-p", "--pass", required=True, help="UDM-REST-API password")
    parser.add_argument("url", help="UDM-REST-API URL")
    args = parser.parse_args()

    udm = UDM.http(args.url, args.user, getattr(args, "pass"))

    main(args.file, args.images, udm)
