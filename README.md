# Nubus Demo

Fill some data into a Nubus installation for demonstration purposes.

**Please note:** This demo data and the import function are not currently being maintained with the product.

## Run

### Prepare

You can use it and adapt it to your needs, but we cannot offer support.

The user data and profile pictures are in the `data/` subdirectory.

The origin of the demo data is [univention-demo-configuration/data/](https://github.com/univention/univention-corporate-server/tree/HEAD/test/univention-demo-configuration/data).
Profile pictures are looked up as `data/images/<firstname>.<lastname>.jpg` (lower case, UTF-8 file names);
users without a matching file are created without a picture.

For a **plain Nubus** without OX, please comment out the variables of the user attributes in `02_import.py`:

```bash
#            isOxUser=True,
#            oxContext=1,
#            oxAccess="premium",
```
(For **openDesk**, a change could be `oxAccess="opendesk_standard",`)

### Run with Docker Compose

Run the importer:
It needs the UDM-REST-API Python client, therefore running is easiest with the
accompanying Docker image using `docker-compose`:

```bash
docker compose run --rm import \
  --user Administrator \
  --pass $PASSWORD \
  https://$NUBUS_HOSTNAME/univention/udm/
```

- Replace `$NUBUS_HOSTNAME` with the hostname of your Nubus instance.

- Replace `$PASSWORD` with the LDAP password. \
  You could retrieve the password e.g. like this:
  
  ```bash
  kubectl get secret nubus-nubus-credentials --template='{{.data.administrator_password}}' | base64 -d
  ```

### Run with Podman Compose

When using Podman instead Docker, use the same steps as above, just modify the `docker-compose.yaml` before:

```bash
yq -i ".services.import.network_mode = \"host\"" docker-compose.yaml
```

Then run the importer:

```bash
podman-compose run --rm import \
  --user Administrator \
  --pass $PASSWORD \
  https://$NUBUS_HOSTNAME/univention/udm/
```

### Run with Podman

When `podman-compose` is not available, it is also possible to import the demo accounts with `podman`:

```bash
podman run --rm -it \
  --name import \
  --platform linux/amd64 \
  -w /app \
  --entrypoint ./import.py \
  -v ./data:/app/data:ro,z \
  -v ./02_import.py:/app/import.py:ro,z \
  artifacts.software-univention.de/nubus/images/udm-rest-api-python-client:0.45.1 \
  --user Administrator \
  --pass $PASSWORD \
  https://$NUBUS_HOSTNAME/univention/udm/
```

## Profile pictures

The profile pictures in `data/images/` were created in December 2026 by Univention
with ChatGPT (OpenAI) image generation. Under OpenAI's terms of use, the output is owned by the account holder,
who dedicates it to the public domain under [CC0 1.0 Universal](LICENSES/CC0-1.0.txt) (SPDX: `CC0-1.0`).
The style reference was Univention's own CC0 avatar set. No photographs, stock images, templates or other
third-party material were used as input. The avatars depict fictional people, not real persons.

## License

This repository follows the [REUSE specification](https://reuse.software/). License texts are in `LICENSES/`,
file annotations in `REUSE.toml` and the SPDX headers of the individual files. Check compliance with `reuse lint`.

## Lint

After the first checkout, install the dependencies:

```bash
poetry install
```

Run the linter/formatter:

```bash
poetry run ruff format .
```
